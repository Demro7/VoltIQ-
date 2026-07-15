from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd
import numpy as np
import os
import sys
import json
import re
import tempfile
import traceback

# ---------------------------------------------------------------------------
# Add parent directory to sys.path so we can import the CV pipeline modules
# (preprocessing/ and recognition/ live one level above ElecPredict_App/)
# ---------------------------------------------------------------------------
_PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)

from preprocessing.pipeline import preprocess
from recognition.paddle_ocr import PaddleOCRReader, read_digits_with_fallback

# ---------------------------------------------------------------------------
# CV Pipeline — singleton reader (loads GPU model once at startup)
# ---------------------------------------------------------------------------
_CONFIG_PATH = os.path.join(_PARENT_DIR, "config.yaml")

print("Initializing PaddleOCR reader (this may take a moment on first run)...")
ocr_reader = PaddleOCRReader(config_path=_CONFIG_PATH, use_gpu=True)
print("PaddleOCR reader ready.")


def _quality_label(confidence: float) -> str:
    """Map OCR confidence to a human-readable quality tier."""
    if confidence >= 0.80:
        return "good"
    if confidence >= 0.50:
        return "fair"
    return "poor"


def _best_numeric_candidate(raw_output: list) -> str | None:
    """Pick the tallest-bbox numeric candidate from PaddleOCR raw output.

    When PaddleOCR detects multiple text regions (e.g. meter reading +
    serial number + labels), this selects the region whose bounding box
    has the greatest height AND whose text contains at least one digit.
    This is a safeguard against loosely-drawn Cropper.js boxes that leak
    peripheral text — 7-segment LCD digits are physically the tallest
    text on the display.

    Returns the filtered digit string of the best candidate, or None if
    no suitable candidate is found (in which case the caller should fall
    back to the default merged-all-text behaviour).
    """
    if not raw_output or raw_output[0] is None:
        return None

    _ARABIC_MAP = str.maketrans(
        "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669",
        "0123456789",
    )

    best_digits = None
    best_height = 0

    for line in raw_output[0]:
        bbox_points, (text, conf) = line[0], line[1]
        # bbox_points is [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
        ys = [pt[1] for pt in bbox_points]
        height = max(ys) - min(ys)

        # Transliterate and extract digits
        translated = str(text).translate(_ARABIC_MAP)
        digits = re.sub(r"[^0-9.]", "", translated)

        if digits and height > best_height:
            best_height = height
            best_digits = digits

    return best_digits


app = Flask(__name__, template_folder='templates', static_folder='static')

# Load the model and feature names
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "xgboost_model_target_days_until_balance_zero_new.joblib")
FEATURES_PATH = os.path.join(BASE_DIR, "xgboost_features.joblib")
SAMPLE_METERS_PATH = os.path.join(BASE_DIR, "sample_meters.json")

# Anomaly models
XGB_ANOMALY_MAIN = os.path.join(BASE_DIR, "xgboost_anomaly_detection_model.joblib")
XGB_ANOMALY_FALLBACK = os.path.join(BASE_DIR, "xgboost_model_anomaly.joblib")
RF_ANOMALY = os.path.join(BASE_DIR, "random_forest_anomaly_detection_model.joblib")

model = None
anomaly_model_xgb = None
anomaly_model_rf = None
feature_names = None
sample_meters_data = []

# Load models
if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        print("Depletion model loaded successfully.")
    except Exception as e:
        print("Error loading depletion model:", e)

# Load XGBoost Anomaly Model (with version incompatibility fallback)
for path in [XGB_ANOMALY_MAIN, XGB_ANOMALY_FALLBACK]:
    if os.path.exists(path):
        try:
            anomaly_model_xgb = joblib.load(path)
            print(f"XGBoost Anomaly model loaded successfully from {os.path.basename(path)}.")
            break
        except Exception as e:
            print(f"Failed to load XGBoost anomaly model from {os.path.basename(path)}: {e}")

# Load Random Forest Anomaly Model
if os.path.exists(RF_ANOMALY):
    try:
        anomaly_model_rf = joblib.load(RF_ANOMALY)
        print("Random Forest Anomaly model loaded successfully.")
    except Exception as e:
        print("Error loading Random Forest anomaly model:", e)

if os.path.exists(FEATURES_PATH):
    try:
        feature_names = joblib.load(FEATURES_PATH)
        print("Feature list loaded successfully.")
    except Exception as e:
        print("Error loading features list:", e)
else:
    print("Feature list file not found at:", FEATURES_PATH)

if os.path.exists(SAMPLE_METERS_PATH):
    try:
        with open(SAMPLE_METERS_PATH, 'r', encoding='utf-8') as f:
            sample_meters_data = json.load(f)
        print("Sample meters data loaded successfully.")
    except Exception as e:
        print("Error loading sample meters:", e)
else:
    print("Sample meters file not found at:", SAMPLE_METERS_PATH)

@app.route('/')
def home():
    return render_template('landing.html')

@app.route('/dashboard')
def dashboard():
    return render_template('index.html')

@app.route('/api/meters')
def get_meters():
    meters = {}
    for record in sample_meters_data:
        m_id = record['meter_id']
        if m_id not in meters:
            meters[m_id] = []
        meters[m_id].append(record)
    return jsonify(meters)

@app.route('/api/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        if model is None or feature_names is None:
            return jsonify({'success': False, 'error': 'Model or feature list is not loaded.'}), 500
        
        # Convert incoming JSON data to DataFrame
        df_input = pd.DataFrame([data])
        
        # Identify categorical columns to get dummies
        categorical_cols = df_input.select_dtypes(include=['object']).columns
        df_encoded = pd.get_dummies(df_input, columns=categorical_cols, drop_first=True)
        
        # Ensure all columns are numeric
        df_encoded = df_encoded.select_dtypes(include=[np.number])
        
        # Reindex columns to match the features used in model training, filling missing categories with 0
        df_model_input = df_encoded.reindex(columns=feature_names, fill_value=0)
        
        # Predict using XGBoost model
        prediction = model.predict(df_model_input)
        ml_days = max(0.0, float(prediction[0]))
        
        # Calculate mathematically expected days (Physics-based fallback)
        daily_kwh = float(data.get('daily_kwh', 15))
        balance_egp = float(data.get('balance_egp', 100))
        tier = int(data.get('current_tariff_tier', 3))
        
        # Standard Egyptian residential tariff rates (EGP/kWh)
        tier_rates = {1: 0.58, 2: 0.68, 3: 0.83, 4: 1.25, 5: 1.40, 6: 1.50, 7: 1.65}
        rate = tier_rates.get(tier, 1.25)
        
        daily_cost = daily_kwh * rate
        math_days = balance_egp / max(0.01, daily_cost)
        
        # Determine if the user is simulating custom parameters or if it's a standalone prediction (e.g., from the OCR page without a loaded meter history)
        original_balance = float(data.get('balance_egp_original', balance_egp))
        original_kwh = float(data.get('daily_kwh_original', daily_kwh))
        is_simulated = (abs(balance_egp - original_balance) > 1.0) or (abs(daily_kwh - original_kwh) > 0.5)
        is_standalone = 'ac_count' not in data and 'rolling_mean_7' not in data
        
        # Use mathematical physics calculation for custom simulated scenarios and standalone OCR predictions to ensure realistic estimates
        if is_simulated or is_standalone:
            result = math_days
        else:
            result = ml_days
        
        return jsonify({
            'success': True,
            'prediction': round(result, 2)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

# ---------------------------------------------------------------------------
# OCR Pipeline API — real CV backend (replaces client-side Tesseract.js)
# ---------------------------------------------------------------------------

@app.route('/api/ocr', methods=['POST'])
def ocr_predict():
    """Run the real CV OCR pipeline on an uploaded meter image.

    Accepts multipart/form-data with:
      - image    : the uploaded photo (required)
      - bbox     : JSON string "[x, y, w, h]" (optional; defaults to full image)
      - reading_type : "balance_egp" | "remaining_kwh" (optional; defaults to "balance_egp")

    Returns JSON:
      { "meter_reading", "reading_type", "confidence", "image_quality", "bbox" }
    """
    tmp_path = None
    try:
        # --- Validate upload ---
        if 'image' not in request.files:
            return jsonify({'success': False, 'error': 'No image file uploaded.'}), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Empty filename.'}), 400

        # --- Save to temp file ---
        suffix = os.path.splitext(file.filename)[1] or '.jpg'
        fd, tmp_path = tempfile.mkstemp(suffix=suffix, prefix='ocr_')
        os.close(fd)
        file.save(tmp_path)

        # --- Parse bbox ---
        import cv2
        img = cv2.imread(tmp_path)
        if img is None:
            return jsonify({'success': False, 'error': 'Cannot read image file.'}), 400

        img_h, img_w = img.shape[:2]
        bbox_param = request.form.get('bbox', None)
        if bbox_param:
            try:
                bbox = tuple(json.loads(bbox_param))  # e.g. "[244,1672,1653,400]"
                if len(bbox) != 4:
                    raise ValueError("bbox must have exactly 4 values")
            except (json.JSONDecodeError, ValueError) as e:
                return jsonify({'success': False, 'error': f'Invalid bbox format: {e}'}), 400
        else:
            bbox = (0, 0, img_w, img_h)

        reading_type = request.form.get('reading_type', 'balance_egp')

        # --- Step 1: Preprocess ---
        prep_result = preprocess(
            image_path=tmp_path,
            bbox=bbox,
            config_path=_CONFIG_PATH,
        )

        # --- Step 2: OCR with fallback ---
        ocr_result = read_digits_with_fallback(
            reader=ocr_reader,
            enhanced_image=prep_result.enhanced,
            perspective_image=prep_result.perspective.image,
        )

        # --- Step 3: Candidate selection safeguard ---
        # If multiple text regions were detected, pick the tallest-bbox
        # numeric candidate to avoid serial numbers / labels leaking in.
        predicted = ocr_result.digits
        if ocr_result.raw_output and ocr_result.raw_output[0] and len(ocr_result.raw_output[0]) > 1:
            best = _best_numeric_candidate(ocr_result.raw_output)
            if best:
                predicted = best

        confidence = ocr_result.confidence
        quality = _quality_label(confidence)
        bbox_list = list(bbox) if bbox != (0, 0, img_w, img_h) else None

        return jsonify({
            'success': True,
            'meter_reading': predicted,
            'reading_type': reading_type,
            'confidence': confidence,
            'image_quality': quality,
            'bbox': bbox_list,
        })

    except FileNotFoundError as e:
        return jsonify({'success': False, 'error': f'File error: {e}'}), 400
    except ValueError as e:
        return jsonify({'success': False, 'error': f'Processing error: {e}'}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'Internal OCR error: {type(e).__name__}: {e}'}), 500
    finally:
        # Clean up temp file
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

@app.route('/ocr')
def ocr_page():
    return render_template('ocr.html')

@app.route('/anomaly')
def anomaly_page():
    return render_template('anomaly.html')

@app.route('/agent')
def agent_page():
    return render_template('agent.html')

@app.route('/api/anomaly', methods=['POST'])
def anomaly_predict():
    try:
        data = request.get_json()
        
        # Select active model
        model_type = data.get('model_type', 'xgboost')
        if model_type == 'random_forest':
            active_model = anomaly_model_rf
        else:
            active_model = anomaly_model_xgb
            
        if active_model is None:
            return jsonify({'success': False, 'error': f'Selected model ({model_type}) is not loaded.'}), 500
        
        # Load the base record if a meter ID and date is provided to fill in default features
        meter_id = data.get('meter_id')
        date = data.get('date')
        
        base_record = {}
        if meter_id and date:
            for record in sample_meters_data:
                if record.get('meter_id') == meter_id and record.get('date') == date:
                    base_record = record.copy()
                    break
        
        # If no base record found, start with empty and use request data
        if not base_record:
            # Try to find any record for the meter to get customer/meter specs
            for record in sample_meters_data:
                if record.get('meter_id') == meter_id:
                    base_record = record.copy()
                    break
        
        # Overlay features passed by the client
        # Clean up data fields
        for key, val in data.items():
            if key not in ['meter_id', 'date', 'model_type']:
                try:
                    # Convert to numeric float/int if possible
                    base_record[key] = float(val) if '.' in str(val) else int(val)
                except ValueError:
                    base_record[key] = val
        
        df_input = pd.DataFrame([base_record])
        
        # Prepare dummy variables for categorical columns
        cat_cols = ['region', 'location_type', 'customer_type', 'meter_type', 'season']
        cols_to_dummy = [c for c in cat_cols if c in df_input.columns]
        if cols_to_dummy:
            df_input_dummies = pd.get_dummies(df_input, columns=cols_to_dummy)
        else:
            df_input_dummies = df_input
            
        # Reindex to match features exactly, filling missing columns with 0
        df_model_input = df_input_dummies.reindex(columns=active_model.feature_names_in_, fill_value=0)
        
        # Run prediction
        prediction = active_model.predict(df_model_input)
        proba = active_model.predict_proba(df_model_input)
        
        pred_class = int(prediction[0])
        pred_proba = float(proba[0][1]) # Class 1 (Anomaly) probability
        
        # Build diagnostic reports based on physical heuristics
        diagnostics = []
        voltage = float(base_record.get('current_voltage', 220))
        earth_leakage = float(base_record.get('earth_leakage_ratio', 0.0039))
        power_mismatch = float(base_record.get('power_mismatch', 0.0))
        instant_power = float(base_record.get('instant_power_kw', 1.5))
        total_kwh = float(base_record.get('total_kwh_since_installation', 8000))
        ac_hours = float(base_record.get('ac_avg_hours_per_day', 4.0))
        
        if voltage < 180:
            diagnostics.append(f"Dangerously Low Voltage: {voltage}V. Grid instability or heavy sag suspected.")
        elif voltage > 255:
            diagnostics.append(f"Dangerously High Voltage: {voltage}V. Grid surge risk detected.")
        else:
            diagnostics.append(f"Voltage is stable: {voltage}V.")
            
        if earth_leakage > 0.15:
            diagnostics.append(f"CRITICAL: Extreme Earth Leakage Ratio ({round(earth_leakage * 100, 2)}%). Potential grounding failure, safety hazard, or illegal line bypass!")
        elif earth_leakage > 0.05:
            diagnostics.append(f"WARNING: Elevated Earth Leakage Ratio ({round(earth_leakage * 100, 2)}%). Ground loop current detected.")
            
        if abs(power_mismatch) > 1.5:
            diagnostics.append(f"CRITICAL: Significant Power Mismatch ({round(power_mismatch, 3)} kW). Discrepancy between actual power draw and measured load. Tampering or theft suspected!")
        elif abs(power_mismatch) > 0.5:
            diagnostics.append(f"WARNING: Moderate Power Mismatch ({round(power_mismatch, 3)} kW). Potential measurement calibration drift.")
            
        if instant_power > 12.0:
            diagnostics.append(f"WARNING: High Instant Power Draw ({round(instant_power, 2)} kW). Circuit overload hazard.")

        if total_kwh > 45000:
            diagnostics.append(f"WARNING: High Cumulative Meter Wear ({round(total_kwh, 1)} kWh). Sensor drift/recalibration recommended.")
        elif total_kwh < 1000:
            diagnostics.append(f"INFO: New Meter Initialization State ({round(total_kwh, 1)} kWh).")
            
        if ac_hours > 18.0:
            diagnostics.append(f"WARNING: High AC Continuous Run-time ({round(ac_hours, 1)} hrs/day). Thermal shunt stress risk.")

        # Extract hour feature
        hour = int(base_record.get('hour', 12))
        
        if (hour < 6 or hour >= 22) and (earth_leakage > 0.05 or abs(power_mismatch) > 0.5):
            diagnostics.append("INFO: Off-peak nocturnal hour active. High hazard activity flags potential theft pattern.")

        # Compute continuous hazard components (0.0 to 1.0)
        leakage_risk = min(1.0, earth_leakage / 0.20)
        mismatch_risk = min(1.0, abs(power_mismatch) / 2.0)
        
        voltage_diff = abs(voltage - 220.0)
        voltage_risk = min(1.0, max(0.0, (voltage_diff - 15.0) / 50.0))
        
        power_risk = min(1.0, max(0.0, (instant_power - 6.0) / 8.0))
        
        # Continuous risk contributions (kWh, AC hours, and nocturnal bypass risk)
        totalkwh_risk = min(0.35, max(0.0, (total_kwh - 100) / 59900.0) * 0.35)
        achours_risk = min(0.25, (ac_hours / 24.0) * 0.25)
        night_risk = 0.15 if (hour < 6 or hour >= 22) else 0.0
        
        # Combine hazard components
        base_max_risk = max(leakage_risk, mismatch_risk, voltage_risk, power_risk)
        dynamic_hazard = min(1.0, base_max_risk + totalkwh_risk + achours_risk + night_risk)
        
        # Fuse model prediction probability with dynamic hardware hazards
        fused_proba = max(pred_proba, dynamic_hazard)
        
        # Determine classification dynamically based on fused probability threshold (0.50)
        pred_class = 1 if fused_proba >= 0.50 else 0
        
        # Determine risk level based on continuous boundaries
        if fused_proba >= 0.75 or earth_leakage > 0.15 or abs(power_mismatch) > 1.5:
            risk_level = "Critical Anomaly"
        elif fused_proba >= 0.25 or earth_leakage > 0.05 or abs(power_mismatch) > 0.5 or voltage < 180 or voltage > 255 or instant_power > 12.0:
            risk_level = "Elevated Risk"
        else:
            risk_level = "Normal"
            
        return jsonify({
            'success': True,
            'prediction': pred_class,
            'probability': round(fused_proba * 100, 2),
            'risk_level': risk_level,
            'diagnostics': diagnostics,
            'model_name': 'Random Forest Classifier' if model_type == 'random_forest' else 'XGBoost Classifier'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

if __name__ == '__main__':
    # Running on port 5000 (disabled auto-reloader to prevent continuous reloading of heavy GPU OCR models)
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)

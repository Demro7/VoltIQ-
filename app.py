"""
app.py -- Streamlit demo UI for the Smart Electricity Meter Reader.

Launch with:
    streamlit run app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
import streamlit as st
from PIL import Image

# Ensure project root is importable
PROJECT_ROOT = str(Path(__file__).resolve().parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from preprocessing.pipeline import preprocess, save_stages
from recognition.paddle_ocr import PaddleOCRReader, read_digits_with_fallback

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

READING_TYPES = {
    "\u0627\u0644\u0631\u0635\u064a\u062f \u0628\u0627\u0644\u062c\u0646\u064a\u0647": "balance_egp",       # الرصيد بالجنيه
    "\u0627\u0644\u0643\u064a\u0644\u0648\u0648\u0627\u0637 \u0627\u0644\u0645\u062a\u0628\u0642\u064a": "remaining_kwh",     # الكيلوواط المتبقي
}

QUALITY_COLORS = {
    "good": "#22c55e",  # green
    "fair": "#f59e0b",  # amber
    "poor": "#ef4444",  # red
}

QUALITY_AR = {
    "good": "\u062c\u064a\u062f\u0629",       # جيدة
    "fair": "\u0645\u0642\u0628\u0648\u0644\u0629",     # مقبولة
    "poor": "\u0636\u0639\u064a\u0641\u0629",     # ضعيفة
}


def quality_label(confidence: float) -> str:
    if confidence >= 0.80:
        return "good"
    if confidence >= 0.50:
        return "fair"
    return "poor"


# ---------------------------------------------------------------------------
# Cached OCR reader (so it doesn't re-init on every rerun)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def get_reader() -> PaddleOCRReader:
    return PaddleOCRReader(use_gpu=True)


# ---------------------------------------------------------------------------
# Page config + global styles
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="\u0642\u0627\u0631\u0626 \u0627\u0644\u0639\u062f\u0627\u062f \u0627\u0644\u0630\u0643\u064a",
    page_icon="\u26a1",
    layout="wide",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    /* Global RTL + font */
    .stApp {
        font-family: 'Cairo', sans-serif;
    }

    /* Title styling */
    .main-title {
        text-align: center;
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #06b6d4, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
        direction: rtl;
    }
    .sub-title {
        text-align: center;
        font-size: 1.1rem;
        color: #94a3b8;
        margin-top: 0;
        direction: rtl;
    }

    /* Result card */
    .result-card {
        background: linear-gradient(135deg, #0f172a, #1e293b);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        direction: rtl;
    }
    .reading-value {
        font-size: 3.5rem;
        font-weight: 800;
        color: #22d3ee;
        letter-spacing: 0.1em;
        font-family: 'Courier New', monospace;
        direction: ltr;
        unicode-bidi: embed;
        margin: 0.5rem 0;
    }
    .reading-label {
        font-size: 1rem;
        color: #94a3b8;
        margin-bottom: 0.2rem;
    }

    /* Confidence bar */
    .conf-bar-bg {
        background: #1e293b;
        border-radius: 8px;
        height: 12px;
        width: 100%;
        margin: 0.3rem 0;
    }
    .conf-bar-fill {
        height: 12px;
        border-radius: 8px;
        transition: width 0.5s ease;
    }

    /* Quality badge */
    .quality-badge {
        display: inline-block;
        padding: 0.25rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
    }

    /* JSON block */
    .json-block {
        background: #0f172a;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem;
        direction: ltr;
        text-align: left;
    }

    /* Sidebar inputs RTL */
    section[data-testid="stSidebar"] {
        direction: rtl;
    }
    section[data-testid="stSidebar"] label {
        direction: rtl;
        text-align: right;
        font-family: 'Cairo', sans-serif;
    }

    /* Hide default Streamlit elements for cleaner presentation */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown('<p class="main-title">\u26a1 \u0642\u0627\u0631\u0626 \u0627\u0644\u0639\u062f\u0627\u062f \u0627\u0644\u0630\u0643\u064a</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">\u0642\u0631\u0627\u0621\u0629 \u0634\u0627\u0634\u0627\u062a \u0639\u062f\u0627\u062f\u0627\u062a \u0627\u0644\u0643\u0647\u0631\u0628\u0627\u0621 \u0627\u0644\u0631\u0642\u0645\u064a\u0629 \u0628\u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0627\u0644\u0631\u0624\u064a\u0629 \u0627\u0644\u062d\u0627\u0633\u0648\u0628\u064a\u0629</p>', unsafe_allow_html=True)
st.markdown("---")


# ---------------------------------------------------------------------------
# Sidebar: inputs
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### \u2699\ufe0f \u0627\u0644\u0625\u0639\u062f\u0627\u062f\u0627\u062a")
    st.markdown("")

    # File uploader
    uploaded = st.file_uploader(
        "\u0631\u0641\u0639 \u0635\u0648\u0631\u0629 \u0627\u0644\u0639\u062f\u0627\u062f",
        type=["jpg", "jpeg", "png"],
        help="\u0627\u062e\u062a\u0631 \u0635\u0648\u0631\u0629 \u0644\u0634\u0627\u0634\u0629 \u0627\u0644\u0639\u062f\u0627\u062f \u0627\u0644\u0631\u0642\u0645\u064a",
    )

    st.markdown("---")

    # Reading type
    reading_label = st.radio(
        "\u0646\u0648\u0639 \u0627\u0644\u0642\u0631\u0627\u0621\u0629",
        list(READING_TYPES.keys()),
        horizontal=True,
    )
    reading_type = READING_TYPES[reading_label]

    st.markdown("---")

    # BBox inputs mode selector
    bbox_mode = st.radio(
        "\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u0634\u0627\u0634\u0629",
        ["\u0627\u0631\u0633\u0645 \u0627\u0644\u0645\u0631\u0628\u0639 \u0639\u0644\u064a \u0627\u0644\u0635\u0648\u0631\u0629", "\u0623\u062f\u062e\u0644 \u0627\u0644\u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u064a\u062f\u0648\u064a\u064b\u0627"],
    )

    # Check if streamlit-cropper is available
    cropper_available = False
    try:
        from streamlit_cropper import st_cropper
        cropper_available = True
    except Exception:
        pass

    if bbox_mode == "\u0627\u0631\u0633\u0645 \u0627\u0644\u0645\u0631\u0628\u0639 \u0639\u0644\u064a \u0627\u0644\u0635\u0648\u0631\u0629" and not cropper_available:
        bbox_mode = "\u0623\u062f\u062e\u0644 \u0627\u0644\u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u064a\u062f\u0648\u064a\u064b\u0627"
        st.warning("\u26a0\ufe0f \u0623\u062f\u0627\u0629 \u0627\u0644\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u0628\u0635\u0631\u064a \u063a\u064a\u0631 \u0645\u062a\u0648\u0641\u0631\u0629. \u062a\u0645 \u062a\u0641\u0639\u064a\u0644 \u0627\u0644\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u064a\u062f\u0648\u064a \u062a\u0644\u0642\u0627\u0626\u064a\u064b\u0627.")

    if bbox_mode == "\u0623\u062f\u062e\u0644 \u0627\u0644\u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u064a\u062f\u0648\u064a\u064b\u0627":
        st.markdown("**\u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u0645\u0646\u0637\u0642\u0629 \u0627\u0644\u0634\u0627\u0634\u0629 (Bounding Box)**")
        st.caption("\u0627\u062a\u0631\u0643 \u0627\u0644\u0642\u064a\u0645 \u0635\u0641\u0631 \u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0627\u0644\u0635\u0648\u0631\u0629 \u0643\u0627\u0645\u0644\u0629")

        col_x, col_y = st.columns(2)
        col_w, col_h = st.columns(2)

        bbox_x = col_x.number_input("X", min_value=0, value=0, step=10)
        bbox_y = col_y.number_input("Y", min_value=0, value=0, step=10)
        bbox_w = col_w.number_input("W", min_value=0, value=0, step=10)
        bbox_h = col_h.number_input("H", min_value=0, value=0, step=10)
    else:
        bbox_x, bbox_y, bbox_w, bbox_h = 0, 0, 0, 0

    st.markdown("---")

    run_btn = st.button(
        "\u25b6\ufe0f  \u062a\u0634\u063a\u064a\u0644 \u0627\u0644\u062a\u062d\u0644\u064a\u0644",
        use_container_width=True,
        type="primary",
    )


# ---------------------------------------------------------------------------
# Main area: processing + results
# ---------------------------------------------------------------------------

# Decode image
if uploaded is not None:
    file_bytes = np.frombuffer(uploaded.read(), dtype=np.uint8)
    original_img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if original_img is None:
        st.error("\u274c \u062a\u0639\u0630\u0631 \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0635\u0648\u0631\u0629. \u062a\u0623\u0643\u062f \u0645\u0646 \u0635\u064a\u063a\u0629 \u0627\u0644\u0645\u0644\u0641.")
        st.stop()

    img_h, img_w = original_img.shape[:2]

    # Determine bbox and render accordingly
    if bbox_mode == "\u0623\u062f\u062e\u0644 \u0627\u0644\u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u064a\u062f\u0648\u064a\u064b\u0627":
        if bbox_w == 0 or bbox_h == 0:
            bbox = (0, 0, img_w, img_h)
            using_full = True
        else:
            bbox = (int(bbox_x), int(bbox_y), int(bbox_w), int(bbox_h))
            using_full = False

        # Show original with bbox overlay (always visible in manual mode)
        display_img = original_img.copy()
        if not using_full:
            x, y, w, h = bbox
            cv2.rectangle(display_img, (x, y), (x + w, y + h), (0, 255, 0), 3)

        # Convert for Streamlit display (BGR -> RGB)
        display_rgb = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)

        if not run_btn:
            st.image(display_rgb, caption="\u0627\u0644\u0635\u0648\u0631\u0629 \u0627\u0644\u0645\u0631\u0641\u0648\u0639\u0629" + ("" if using_full else " (\u0645\u0639 \u0625\u0637\u0627\u0631 \u0627\u0644\u0645\u0646\u0637\u0642\u0629)"), use_container_width=True)
            st.info("\u0627\u0636\u063a\u0637 **\u062a\u0634\u063a\u064a\u0644 \u0627\u0644\u062a\u062d\u0644\u064a\u0644** \u0641\u064a \u0627\u0644\u0634\u0631\u064a\u0637 \u0627\u0644\u062c\u0627\u0646\u0628\u064a \u0644\u0628\u062f\u0621 \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0639\u062f\u0627\u062f")
    else:
        # Visual mode using st_cropper
        try:
            pil_img = Image.fromarray(cv2.cvtColor(original_img, cv2.COLOR_BGR2RGB))
            st.markdown("### \u0627\u0633\u062d\u0628 \u0627\u0644\u0645\u0631\u0628\u0639 \u0644\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u0634\u0627\u0633\u0629 \u0628\u062f\u0642\u0629")
            
            rect = st_cropper(
                pil_img,
                realtime_update=True,
                box_color='#22d3ee',
                return_type='box',
                should_resize_image=True,
                key="visual_cropper",
            )
            
            bbox = (rect['left'], rect['top'], rect['width'], rect['height'])
            using_full = False
            
            st.caption(f"\u0627\u0644\u0645\u0646\u0637\u0642\u0629 \u0627\u0644\u0645\u062d\u062f\u062f\u0625: X={bbox[0]}, Y={bbox[1]}, W={bbox[2]}, H={bbox[3]}")
            
            if not run_btn:
                st.info("\u0627\u0636\u063a\u0637 **\u062a\u0634\u063a\u064a\u0644 \u0627\u0644\u062a\u062d\u0644\u064a\u0644** \u0641\u064a \u0627\u0644\u0634\u0631\u064a\u0637 \u0627\u0644\u062c\u0627\u0646\u0628\u064a \u0644\u0628\u062f\u0621 \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0639\u062f\u0627\u062f")
        except Exception as e:
            import traceback
            traceback.print_exc()
            st.exception(e)
            st.error(f"\u26a0\ufe0f \u062d\u062f\u062b \u062e\u0637\u0623 \u0623\u062b\u0646\u0627\u0621 \u062a\u062d\u0645\u064a\u0644 \u0623\u062f\u0627\u0621 \u0627\u0644\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u0628\u0635\u0631\u064a: {e}")
            st.info("\u062a\u0645 \u0627\u0644\u062a\u062d\u0648\u064a\u0644 \u0644\u0644\u062a\u062d\u062f\u064a\u062f \u0627\u0644\u064a\u062f\u0648\u064a.")
            bbox = (0, 0, img_w, img_h)
            using_full = True
            
            if not run_btn:
                st.image(cv2.cvtColor(original_img, cv2.COLOR_BGR2RGB), caption="\u0627\u0644\u0635\u0648\u0631\u0629 \u0627\u0644\u0645\u0631\u0641\u0648\u0639\u0629", use_container_width=True)
                st.info("\u0627\u0636\u063a\u0637 **\u062a\u0634\u063a\u064a\u0644 \u0627\u0644\u062a\u062d\u0644\u064a\u0644** \u0641\u064a \u0627\u0644\u0634\u0631\u064a\u0637 \u0627\u0644\u062c\u0627\u0646\u0628\u064a \u0644\u0628\u062f\u0621 \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0639\u062f\u0627\u062f")

    # Ensure display_rgb is defined for the result display block
    if 'bbox' in locals() and 'original_img' in locals() and original_img is not None:
        display_img = original_img.copy()
        if 'using_full' in locals() and not using_full:
            x, y, w, h = bbox
            cv2.rectangle(display_img, (x, y), (x + w, y + h), (0, 255, 0), 3)
        display_rgb = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)

    if run_btn:
        try:
            with st.spinner("\u062c\u0627\u0631\u064a \u062a\u062d\u0644\u064a\u0644 \u0627\u0644\u0635\u0648\u0631\u0629..."):
                # Step 1: Preprocessing
                prep_result = preprocess(image_path=original_img, bbox=bbox)

                # Step 2: OCR
                reader = get_reader()
                ocr_result = read_digits_with_fallback(
                    reader=reader,
                    enhanced_image=prep_result.enhanced,
                    perspective_image=prep_result.perspective.image,
                )

                predicted = ocr_result.digits
                confidence = ocr_result.confidence
                quality = quality_label(confidence)

            # --- Display results ---

            # Side-by-side images
            st.markdown("### \u0645\u0631\u0627\u062d\u0644 \u0627\u0644\u0645\u0639\u0627\u0644\u062c\u0629")
            col_orig, col_crop, col_enh = st.columns(3)

            with col_orig:
                st.image(display_rgb, caption="\u0627\u0644\u0635\u0648\u0631\u0629 \u0627\u0644\u0623\u0635\u0644\u064a\u0629", use_container_width=True)

            with col_crop:
                cropped_rgb = cv2.cvtColor(prep_result.cropped, cv2.COLOR_BGR2RGB)
                st.image(cropped_rgb, caption="\u0628\u0639\u062f \u0627\u0644\u0642\u0635", use_container_width=True)

            with col_enh:
                st.image(prep_result.enhanced, caption="\u0628\u0639\u062f \u0627\u0644\u062a\u062d\u0633\u064a\u0646", use_container_width=True)

            st.markdown("---")

            # Result card -- using native Streamlit components for reliability
            st.markdown("### \u0627\u0644\u0646\u062a\u064a\u062c\u0629")

            # Large meter reading display
            reading_display = predicted if predicted else "--"
            st.markdown(
                f'<div style="text-align:center; padding:1rem 0;">'
                f'<p style="color:#94a3b8; font-size:1rem; margin-bottom:0.2rem;">\u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0639\u062f\u0627\u062f</p>'
                f'<p style="font-size:3.5rem; font-weight:800; color:#22d3ee;'
                f' font-family:Courier New,monospace; letter-spacing:0.1em;'
                f' margin:0.5rem 0; direction:ltr;">{reading_display}</p>'
                f'<p style="color:#94a3b8; font-size:1rem;">{reading_label}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

            # Metrics row using native st.metric + st.progress
            quality_color = QUALITY_COLORS[quality]
            quality_ar = QUALITY_AR[quality]
            conf_pct = int(confidence * 100)

            met_col1, met_col2, met_col3 = st.columns(3)

            with met_col1:
                st.metric(
                    label="\u0627\u0644\u062b\u0642\u0629",
                    value=f"{conf_pct}%",
                )
                st.progress(min(conf_pct, 100))

            with met_col2:
                st.metric(
                    label="\u062c\u0648\u062f\u0629 \u0627\u0644\u0635\u0648\u0631\u0629",
                    value=quality_ar,
                )
                if quality == "good":
                    st.success("\u062c\u0648\u062f\u0629 \u0645\u0645\u062a\u0627\u0632\u0629")
                elif quality == "fair":
                    st.warning("\u062c\u0648\u062f\u0629 \u0645\u0642\u0628\u0648\u0644\u0629")
                else:
                    st.error("\u062c\u0648\u062f\u0629 \u0636\u0639\u064a\u0641\u0629")

            with met_col3:
                st.metric(
                    label="\u0646\u0648\u0639 \u0627\u0644\u0642\u0631\u0627\u0621\u0629",
                    value=reading_label,
                )

            st.markdown("")

            # JSON contract output
            bbox_list = list(bbox) if not using_full else None
            output_contract = {
                "meter_reading": predicted,
                "reading_type": reading_type,
                "confidence": confidence,
                "image_quality": quality,
                "bbox": bbox_list,
            }

            with st.expander("\u0639\u0631\u0636 \u0627\u0644\u0646\u0627\u062a\u062c \u0628\u0635\u064a\u063a\u0629 JSON", expanded=False):
                st.json(output_contract)

            # Save stages
            save_stages(prep_result, output_dir="results/demo_output", prefix="app")

        except FileNotFoundError as e:
            st.error(f"\u274c \u062e\u0637\u0623: \u0644\u0645 \u064a\u062a\u0645 \u0627\u0644\u0639\u062b\u0648\u0631 \u0639\u0644\u0649 \u0627\u0644\u0645\u0644\u0641 \u2014 {e}")

        except ImportError as e:
            st.error(
                "\u274c \u062e\u0637\u0623: \u0645\u0643\u062a\u0628\u0629 \u0645\u0637\u0644\u0648\u0628\u0629 \u063a\u064a\u0631 \u0645\u062b\u0628\u062a\u0629\n\n"
                f"`{e}`\n\n"
                "\u0642\u0645 \u0628\u062a\u0634\u063a\u064a\u0644: `pip install -r requirements.txt`"
            )

        except ValueError as e:
            st.error(
                "\u274c \u062e\u0637\u0623 \u0641\u064a \u0625\u062d\u062f\u0627\u062b\u064a\u0627\u062a \u0627\u0644\u0645\u0646\u0637\u0642\u0629\n\n"
                f"{e}\n\n"
                "\u062a\u0623\u0643\u062f \u0645\u0646 \u0625\u062f\u062e\u0627\u0644 \u0642\u064a\u0645 X, Y, W, H \u0635\u062d\u064a\u062d\u0629 \u0623\u0648 \u0627\u062a\u0631\u0643\u0647\u0627 \u0635\u0641\u0631 \u0644\u0627\u0633\u062a\u062e\u062f\u0627\u0645 \u0627\u0644\u0635\u0648\u0631\u0629 \u0643\u0627\u0645\u0644\u0629."
            )

        except Exception as e:
            st.error(
                "\u274c \u062d\u062f\u062b \u062e\u0637\u0623 \u063a\u064a\u0631 \u0645\u062a\u0648\u0642\u0639\n\n"
                f"`{type(e).__name__}: {e}`\n\n"
                "\u064a\u0631\u062c\u0649 \u0627\u0644\u0645\u062d\u0627\u0648\u0644\u0629 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649 \u0623\u0648 \u0627\u0644\u062a\u062d\u0642\u0642 \u0645\u0646 \u062c\u0648\u062f\u0629 \u0627\u0644\u0635\u0648\u0631\u0629."
            )

else:
    # No image uploaded yet -- show welcome
    st.markdown("""
    <div style="text-align: center; padding: 3rem; color: #64748b; direction: rtl;">
        <p style="font-size: 4rem; margin-bottom: 0;">&#x1f4f7;</p>
        <p style="font-size: 1.3rem; font-weight: 600;">\u0627\u0631\u0641\u0639 \u0635\u0648\u0631\u0629 \u0639\u062f\u0627\u062f \u0627\u0644\u0643\u0647\u0631\u0628\u0627\u0621 \u0644\u0644\u0628\u062f\u0621</p>
        <p>\u0627\u0633\u062a\u062e\u062f\u0645 \u0627\u0644\u0634\u0631\u064a\u0637 \u0627\u0644\u062c\u0627\u0646\u0628\u064a \u0644\u0631\u0641\u0639 \u0627\u0644\u0635\u0648\u0631\u0629 \u0648\u0636\u0628\u0637 \u0627\u0644\u0625\u0639\u062f\u0627\u062f\u0627\u062a</p>
    </div>
    """, unsafe_allow_html=True)

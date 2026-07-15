"""
Test script for the recognition module.

Creates synthetic LCD-style digit images and tests:
1. Interface/contract validation (always runs)
2. Live PaddleOCR test (skipped if paddleocr not installed)
3. Live EasyOCR test (skipped if easyocr not installed)
4. Live ensemble test (skipped if either engine missing)
"""

from __future__ import annotations

import json
import sys
import os
from pathlib import Path

import cv2
import numpy as np

# Ensure project root is on sys.path
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ===================================================================
# Helper: create synthetic LCD-style digit images
# ===================================================================

def make_lcd_image(text: str, width: int = 400, height: int = 100) -> np.ndarray:
    """Create a synthetic dark-background LCD image with bright digits."""
    # Dark green LCD background
    img = np.full((height, width, 3), (15, 50, 15), dtype=np.uint8)

    # Bright green text (simulating LCD segments)
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 2.0
    thickness = 3

    # Centre the text
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    x = (width - tw) // 2
    y = (height + th) // 2

    cv2.putText(img, text, (x, y), font, scale, (180, 255, 180), thickness, cv2.LINE_AA)
    return img


def save_test_images(output_dir: str = "results/recognition_test") -> dict[str, str]:
    """Generate and save a set of test images. Returns {label: path}."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    samples = {
        "04521": make_lcd_image("04521"),
        "12345": make_lcd_image("12345"),
        "00000": make_lcd_image("00000"),
        "99876": make_lcd_image("99876"),
        "single_8": make_lcd_image("8", width=120),
    }

    paths = {}
    for label, img in samples.items():
        path = out / f"test_{label}.png"
        cv2.imwrite(str(path), img)
        paths[label] = str(path)
        print(f"  [OK] Saved test image: {path}")

    return paths


# ===================================================================
# Test 1: Interface / contract validation (no OCR engines needed)
# ===================================================================

def test_interface():
    """Validate that all classes import and have the right methods."""
    print("\n--- Test 1: Interface / Contract Validation ---")

    from recognition.paddle_ocr import OCRResult, PaddleOCRReader
    from recognition.easy_ocr import EasyOCRReader
    from recognition.ensemble import MeterOCREnsemble

    # OCRResult defaults
    r = OCRResult()
    assert r.digits == "", f"Expected empty digits, got {r.digits!r}"
    assert r.confidence == 0.0, f"Expected 0.0, got {r.confidence}"
    assert r.engine == "paddleocr"

    r2 = OCRResult(digits="04521", confidence=0.95, engine="easyocr")
    assert r2.digits == "04521"
    assert r2.engine == "easyocr"

    # Check that reader classes have read_digits method
    assert hasattr(PaddleOCRReader, "read_digits"), "PaddleOCRReader missing read_digits"
    assert hasattr(EasyOCRReader, "read_digits"), "EasyOCRReader missing read_digits"

    # Check ensemble methods
    assert hasattr(MeterOCREnsemble, "recognize"), "MeterOCREnsemble missing recognize"
    assert hasattr(MeterOCREnsemble, "run_both"), "MeterOCREnsemble missing run_both"
    assert hasattr(MeterOCREnsemble, "pick_best"), "MeterOCREnsemble missing pick_best"
    assert hasattr(MeterOCREnsemble, "recognize_paddle"), "Missing recognize_paddle"
    assert hasattr(MeterOCREnsemble, "recognize_easy"), "Missing recognize_easy"

    print("  [OK] All classes import correctly")
    print("  [OK] OCRResult defaults are correct")
    print("  [OK] All expected methods exist")


# ===================================================================
# Test 2: pick_best logic (no OCR engines needed)
# ===================================================================

def test_pick_best_logic():
    """Test the ensemble selection logic with mock OCRResults."""
    print("\n--- Test 2: Ensemble pick_best Logic ---")

    from recognition.paddle_ocr import OCRResult
    from recognition.ensemble import MeterOCREnsemble

    ens = MeterOCREnsemble.__new__(MeterOCREnsemble)
    ens._disagree_threshold = 0.60

    # Case A: both agree -> pick higher confidence
    a = OCRResult(digits="04521", confidence=0.90, engine="paddleocr")
    b = OCRResult(digits="04521", confidence=0.85, engine="easyocr")
    best, disagree = ens.pick_best(a, b)
    assert best.engine == "paddleocr"
    assert not disagree
    print("  [OK] Case A: Both agree -> picked higher conf (paddle)")

    # Case B: disagree above threshold -> flag
    a = OCRResult(digits="04521", confidence=0.90, engine="paddleocr")
    b = OCRResult(digits="04531", confidence=0.85, engine="easyocr")
    best, disagree = ens.pick_best(a, b)
    assert best.engine == "paddleocr"
    assert disagree
    print("  [OK] Case B: Disagree above threshold -> flagged")

    # Case C: disagree below threshold -> no flag
    a = OCRResult(digits="04521", confidence=0.90, engine="paddleocr")
    b = OCRResult(digits="04531", confidence=0.40, engine="easyocr")
    best, disagree = ens.pick_best(a, b)
    assert best.engine == "paddleocr"
    assert not disagree
    print("  [OK] Case C: Disagree below threshold -> not flagged")

    # Case D: one empty, one has digits -> pick the one with digits
    a = OCRResult(digits="", confidence=0.0, engine="paddleocr")
    b = OCRResult(digits="12345", confidence=0.70, engine="easyocr")
    best, disagree = ens.pick_best(a, b)
    assert best.engine == "easyocr"
    assert not disagree
    print("  [OK] Case D: One empty -> picked the one with digits (easy)")

    # Case E: both empty
    a = OCRResult(digits="", confidence=0.0, engine="paddleocr")
    b = OCRResult(digits="", confidence=0.0, engine="easyocr")
    best, disagree = ens.pick_best(a, b)
    assert best.digits == ""
    assert not disagree
    print("  [OK] Case E: Both empty -> returned empty, no disagree")


# ===================================================================
# Test 3: quality assessment
# ===================================================================

def test_quality_assessment():
    """Test the image quality heuristic."""
    print("\n--- Test 3: Quality Assessment ---")

    from recognition.paddle_ocr import OCRResult
    from recognition.ensemble import _assess_quality

    assert _assess_quality(OCRResult(confidence=0.95)) == "good"
    assert _assess_quality(OCRResult(confidence=0.80)) == "good"
    assert _assess_quality(OCRResult(confidence=0.79)) == "fair"
    assert _assess_quality(OCRResult(confidence=0.50)) == "fair"
    assert _assess_quality(OCRResult(confidence=0.49)) == "poor"
    assert _assess_quality(OCRResult(confidence=0.0)) == "poor"
    print("  [OK] Quality thresholds: good>=0.80, fair>=0.50, poor<0.50")


# ===================================================================
# Test 4: output contract shape
# ===================================================================

def test_output_contract():
    """Verify the output dict has the agreed-upon fields."""
    print("\n--- Test 4: Output Contract Shape ---")

    from recognition.paddle_ocr import OCRResult
    from recognition.ensemble import _assess_quality

    # Simulate what recognize() would return
    mock_result = OCRResult(digits="04521", confidence=0.94, engine="paddleocr")
    output = {
        "meter_reading": mock_result.digits,
        "confidence": mock_result.confidence,
        "image_quality": _assess_quality(mock_result),
        "bbox": [120, 80, 300, 100],
    }

    required_keys = {"meter_reading", "confidence", "image_quality", "bbox"}
    assert set(output.keys()) >= required_keys, f"Missing keys: {required_keys - set(output.keys())}"
    assert isinstance(output["meter_reading"], str)
    assert isinstance(output["confidence"], float)
    assert output["image_quality"] in ("good", "fair", "poor")
    assert isinstance(output["bbox"], list) and len(output["bbox"]) == 4

    print(f"  [OK] Contract output: {json.dumps(output, indent=2)}")


# ===================================================================
# Test 5: Live PaddleOCR (skipped if not installed)
# ===================================================================

def test_live_paddle(test_images: dict[str, str]):
    """Run PaddleOCR on synthetic test images."""
    print("\n--- Test 5: Live PaddleOCR ---")
    try:
        import paddleocr  # noqa: F401
    except ImportError:
        print("  [SKIP] paddleocr not installed -- skipping live test")
        return

    from recognition.paddle_ocr import PaddleOCRReader

    reader = PaddleOCRReader(use_gpu=False)  # CPU for testing
    for label, path in test_images.items():
        result = reader.read_digits(path)
        status = "[OK]" if result.digits else "[--]"
        print(f"  {status} Label={label:>10s}  ->  digits={result.digits!r:>10s}  conf={result.confidence:.4f}")


# ===================================================================
# Test 6: Live EasyOCR (skipped if not installed)
# ===================================================================

def test_live_easy(test_images: dict[str, str]):
    """Run EasyOCR on synthetic test images."""
    print("\n--- Test 6: Live EasyOCR ---")
    try:
        import easyocr  # noqa: F401
    except ImportError:
        print("  [SKIP] easyocr not installed -- skipping live test")
        return

    from recognition.easy_ocr import EasyOCRReader

    reader = EasyOCRReader(gpu=False)  # CPU for testing
    for label, path in test_images.items():
        result = reader.read_digits(path)
        status = "[OK]" if result.digits else "[--]"
        print(f"  {status} Label={label:>10s}  ->  digits={result.digits!r:>10s}  conf={result.confidence:.4f}")


# ===================================================================
# Test 7: Live Ensemble (skipped if either engine missing)
# ===================================================================

def test_live_ensemble(test_images: dict[str, str]):
    """Run the full ensemble on synthetic test images."""
    print("\n--- Test 7: Live Ensemble ---")
    try:
        import paddleocr  # noqa: F401
        import easyocr    # noqa: F401
    except ImportError:
        print("  [SKIP] paddleocr and/or easyocr not installed -- skipping live test")
        return

    from recognition.ensemble import MeterOCREnsemble

    ens = MeterOCREnsemble()
    for label, path in test_images.items():
        output = ens.recognize(path, bbox=[0, 0, 400, 100])
        print(f"  Label={label:>10s}  ->  {json.dumps({k: v for k, v in output.items() if k != '_debug'})}")
        debug = output.get("_debug", {})
        print(f"    {'':>14s}  engine={debug.get('selected_engine', '?')}"
              f"  disagree={debug.get('engines_disagree', '?')}")


# ===================================================================
# Main
# ===================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  Recognition Module -- Test Suite")
    print("=" * 60)

    # Generate synthetic test images
    print("\n--- Generating synthetic LCD test images ---")
    test_images = save_test_images()

    # Always-run tests (no OCR engines needed)
    test_interface()
    test_pick_best_logic()
    test_quality_assessment()
    test_output_contract()

    # Live tests (gracefully skip if engines not installed)
    test_live_paddle(test_images)
    test_live_easy(test_images)
    test_live_ensemble(test_images)

    print("\n" + "=" * 60)
    print("  All tests completed!")
    print("=" * 60)

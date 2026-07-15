"""Verify decimal point preservation through the exact app.py code path."""
import sys
sys.path.insert(0, ".")

import cv2
import numpy as np
from preprocessing.pipeline import preprocess
from recognition.paddle_ocr import PaddleOCRReader

# Create a synthetic image with "002.5" to test decimal handling
def make_test_image():
    img = np.full((600, 800, 3), (15, 50, 15), dtype=np.uint8)
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(img, "002.5", (200, 350), font, 4, (180, 255, 180), 6, cv2.LINE_AA)
    return img

img = make_test_image()
bbox = (150, 200, 500, 250)

# Same code path as app.py
prep_result = preprocess(image_path=img, bbox=bbox)
reader = PaddleOCRReader(use_gpu=False)
ocr_result = reader.read_digits(prep_result.enhanced)

predicted = ocr_result.digits
confidence = ocr_result.confidence

print(f"Predicted : {predicted!r}")
print(f"Confidence: {confidence:.4f}")
print(f"Has dot   : {'.' in predicted}")
print()

if "." in predicted:
    print("[OK] Decimal point preserved correctly!")
else:
    print("[WARN] Decimal point NOT found in output")
    print(f"       Raw OCR output: {ocr_result.raw_output}")

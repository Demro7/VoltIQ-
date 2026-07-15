"""Recognition module -- PaddleOCR (primary) and EasyOCR (fallback) digit reading.

Public API
----------
- ``PaddleOCRReader``   -- PaddleOCR (PP-OCRv4) wrapper
- ``EasyOCRReader``     -- EasyOCR fallback wrapper
- ``MeterOCREnsemble``  -- dual-engine ensemble with output contract
- ``OCRResult``         -- standardised result dataclass
"""

from recognition.paddle_ocr import OCRResult, PaddleOCRReader, read_digits_with_fallback
from recognition.easy_ocr import EasyOCRReader
from recognition.ensemble import MeterOCREnsemble

__all__ = [
    "OCRResult",
    "PaddleOCRReader",
    "EasyOCRReader",
    "MeterOCREnsemble",
    "read_digits_with_fallback",
]

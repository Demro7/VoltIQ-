"""
paddle_ocr.py -- PaddleOCR (PP-OCRv4) inference wrapper.

Primary OCR engine for reading 7-segment digit displays.
Supports Arabic and English digits/labels.

Usage
-----
    from recognition.paddle_ocr import PaddleOCRReader

    reader = PaddleOCRReader()          # uses config.yaml defaults
    result = reader.read_digits(image)  # numpy array or file path
    print(result.digits, result.confidence)
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import yaml

logger = logging.getLogger(__name__)

# Arabic-Indic digit mapping (U+0660..U+0669 -> 0..9)
_ARABIC_DIGIT_MAP = str.maketrans(
    "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669",
    "0123456789",
)


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------

@dataclass
class OCRResult:
    """Standardised OCR output shared across all recognition engines.

    Attributes
    ----------
    digits : str
        Extracted digit string (numeric characters only).
    confidence : float
        Mean confidence across recognised text regions (0.0 -- 1.0).
    raw_output : list
        The raw output structure from the OCR engine for debugging.
    engine : str
        Name of the OCR engine that produced this result.
    """

    digits: str = ""
    confidence: float = 0.0
    raw_output: list = field(default_factory=list)
    engine: str = "paddleocr"


# ---------------------------------------------------------------------------
# Config loader
# ---------------------------------------------------------------------------

def _load_paddle_config(config_path: str | Path = "config.yaml") -> dict:
    """Return the ``recognition.paddleocr`` section from config.yaml."""
    defaults = {
        "lang": "en",
        "use_angle_cls": True,
        "use_gpu": True,
        "det": False,
        "rec_model_dir": None,
    }
    try:
        with open(config_path, encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh) or {}
        section = cfg.get("recognition", {}).get("paddleocr", {})
        return {**defaults, **section}
    except FileNotFoundError:
        return defaults


# ---------------------------------------------------------------------------
# Reader class
# ---------------------------------------------------------------------------

class PaddleOCRReader:
    """Thin wrapper around PaddleOCR for meter-digit recognition.

    The heavy ``PaddleOCR`` object is created lazily on the first call
    to :meth:`read_digits` so that importing this module stays fast.

    Parameters
    ----------
    config_path : str | Path
        Path to ``config.yaml``.
    **overrides
        Any key from the ``recognition.paddleocr`` config section can be
        overridden here (e.g. ``lang="ar"``, ``use_gpu=False``).
    """

    def __init__(
        self, config_path: str | Path = "config.yaml", **overrides: Any
    ) -> None:
        self._cfg = {**_load_paddle_config(config_path), **overrides}
        self._ocr: Any | None = None  # lazy init

    # -- lazy init ----------------------------------------------------------

    def _get_ocr(self) -> Any:
        """Initialise the PaddleOCR engine on first use."""
        if self._ocr is None:
            try:
                from paddleocr import PaddleOCR
            except ImportError as exc:
                raise ImportError(
                    "paddleocr is not installed.  "
                    "Install with:  pip install paddlepaddle-gpu paddleocr"
                ) from exc

            init_kwargs: dict[str, Any] = {
                "use_angle_cls": self._cfg["use_angle_cls"],
                "lang": self._cfg["lang"],
                "use_gpu": self._cfg["use_gpu"],
                "show_log": False,
            }

            # Use detection model only if explicitly enabled
            # (default is False -- YOLO handles detection upstream)
            if not self._cfg.get("det", False):
                init_kwargs["det"] = False

            rec_dir = self._cfg.get("rec_model_dir")
            if rec_dir:
                init_kwargs["rec_model_dir"] = rec_dir

            logger.info("Initialising PaddleOCR with: %s", init_kwargs)
            self._ocr = PaddleOCR(**init_kwargs)

        return self._ocr

    # -- public API ---------------------------------------------------------

    def read_digits(self, image: np.ndarray | str | Path) -> OCRResult:
        """Run OCR on *image* and return extracted digits + confidence.

        Parameters
        ----------
        image : np.ndarray | str | Path
            A preprocessed image (numpy array) **or** a file path.

        Returns
        -------
        OCRResult
            ``.digits`` contains only numeric characters (Arabic-Indic
            digits are transliterated to Western 0--9).  ``.confidence``
            is the mean across all recognised regions.
        """
        # Load image if a path was provided
        if isinstance(image, (str, Path)):
            img = cv2.imread(str(image))
            if img is None:
                logger.warning("Cannot read image: %s", image)
                return OCRResult(engine="paddleocr")
        else:
            img = image

        if img.size == 0:
            logger.warning("Empty image passed to PaddleOCR")
            return OCRResult(engine="paddleocr")

        # Run OCR
        ocr = self._get_ocr()
        raw = ocr.ocr(img, cls=self._cfg["use_angle_cls"])

        # PaddleOCR returns a list of pages; each page is a list of
        # (bbox, (text, confidence)) tuples -- or None if nothing found.
        if not raw or raw[0] is None:
            logger.info("PaddleOCR found no text in the image")
            return OCRResult(raw_output=raw or [], engine="paddleocr")

        texts: list[str] = []
        confidences: list[float] = []

        for line in raw[0]:
            # line = [bbox_points, (text, conf)]
            text, conf = line[1]
            texts.append(str(text))
            confidences.append(float(conf))

        # Merge all recognised text and filter to digits only
        merged = " ".join(texts)
        # Transliterate Arabic-Indic digits to Western
        merged = merged.translate(_ARABIC_DIGIT_MAP)
        # Keep only digits and decimal points (meter displays show values like "002.5")
        digits = re.sub(r"[^0-9.]", "", merged)

        avg_conf = sum(confidences) / len(confidences) if confidences else 0.0

        result = OCRResult(
            digits=digits,
            confidence=round(avg_conf, 4),
            raw_output=raw,
            engine="paddleocr",
        )
        logger.info(
            "PaddleOCR result: digits=%r  confidence=%.4f",
            result.digits,
            result.confidence,
        )
        return result


def read_digits_with_fallback(
    reader: PaddleOCRReader,
    enhanced_image: np.ndarray,
    perspective_image: np.ndarray,
) -> OCRResult:
    """Run PaddleOCR on the enhanced image, falling back to grayscale perspective if dot is lost."""
    from preprocessing.enhance import to_grayscale

    ocr_result = reader.read_digits(enhanced_image)

    # Fallback to perspective grayscale if decimal point is missing
    if "." not in ocr_result.digits:
        msg = "      [INFO] No decimal point in binarized image; trying grayscale fallback..."
        print(msg, flush=True)
        logger.info(msg)
        
        gray_fallback = to_grayscale(perspective_image)
        fallback_res = reader.read_digits(gray_fallback)
        if "." in fallback_res.digits:
            ocr_result = fallback_res
            msg_ok = "      [INFO] Decimal point successfully recovered!"
            print(msg_ok, flush=True)
            logger.info(msg_ok)

    return ocr_result


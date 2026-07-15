"""
easy_ocr.py -- EasyOCR inference wrapper.

Fallback / comparison baseline OCR engine.
Supports Arabic and English digits/labels.

Usage
-----
    from recognition.easy_ocr import EasyOCRReader

    reader = EasyOCRReader()            # uses config.yaml defaults
    result = reader.read_digits(image)  # numpy array or file path
    print(result.digits, result.confidence)
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import yaml

from recognition.paddle_ocr import OCRResult  # shared result type

logger = logging.getLogger(__name__)

# Arabic-Indic digit mapping (U+0660..U+0669 -> 0..9)
_ARABIC_DIGIT_MAP = str.maketrans(
    "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669",
    "0123456789",
)


# ---------------------------------------------------------------------------
# Config loader
# ---------------------------------------------------------------------------

def _load_easy_config(config_path: str | Path = "config.yaml") -> dict:
    """Return the ``recognition.easyocr`` section from config.yaml."""
    defaults = {
        "lang_list": ["en", "ar"],
        "gpu": True,
    }
    try:
        with open(config_path, encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh) or {}
        section = cfg.get("recognition", {}).get("easyocr", {})
        return {**defaults, **section}
    except FileNotFoundError:
        return defaults


# ---------------------------------------------------------------------------
# Reader class
# ---------------------------------------------------------------------------

class EasyOCRReader:
    """Thin wrapper around EasyOCR for meter-digit recognition.

    The heavy ``easyocr.Reader`` object is created lazily on the first
    call to :meth:`read_digits`.

    Parameters
    ----------
    config_path : str | Path
        Path to ``config.yaml``.
    **overrides
        Any key from the ``recognition.easyocr`` config section can be
        overridden here (e.g. ``lang_list=["en"]``, ``gpu=False``).
    """

    def __init__(
        self, config_path: str | Path = "config.yaml", **overrides: Any
    ) -> None:
        self._cfg = {**_load_easy_config(config_path), **overrides}
        self._reader: Any | None = None  # lazy init

    # -- lazy init ----------------------------------------------------------

    def _get_reader(self) -> Any:
        """Initialise the EasyOCR Reader on first use."""
        if self._reader is None:
            try:
                import easyocr
            except ImportError as exc:
                raise ImportError(
                    "easyocr is not installed.  "
                    "Install with:  pip install easyocr"
                ) from exc

            lang_list = self._cfg["lang_list"]
            use_gpu = self._cfg.get("gpu", True)

            logger.info(
                "Initialising EasyOCR with: lang_list=%s, gpu=%s",
                lang_list,
                use_gpu,
            )
            self._reader = easyocr.Reader(lang_list, gpu=use_gpu)

        return self._reader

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
            Same contract as :class:`recognition.paddle_ocr.PaddleOCRReader`.
            ``.digits`` contains only numeric characters.
        """
        # Load image if a path was provided
        if isinstance(image, (str, Path)):
            img = cv2.imread(str(image))
            if img is None:
                logger.warning("Cannot read image: %s", image)
                return OCRResult(engine="easyocr")
        else:
            img = image

        if img.size == 0:
            logger.warning("Empty image passed to EasyOCR")
            return OCRResult(engine="easyocr")

        # Run OCR
        reader = self._get_reader()
        # EasyOCR returns: [(bbox, text, confidence), ...]
        raw = reader.readtext(img)

        if not raw:
            logger.info("EasyOCR found no text in the image")
            return OCRResult(raw_output=[], engine="easyocr")

        texts: list[str] = []
        confidences: list[float] = []

        for bbox, text, conf in raw:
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
            engine="easyocr",
        )
        logger.info(
            "EasyOCR result: digits=%r  confidence=%.4f",
            result.digits,
            result.confidence,
        )
        return result

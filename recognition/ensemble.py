"""
ensemble.py -- Combine and compare outputs from PaddleOCR and EasyOCR.

Runs both engines on the same image and:
- Picks the result with the higher confidence score.
- Flags disagreement when both engines return different digit strings
  above a confidence threshold (useful for debugging / evaluation).
- Produces the final output matching the module contract.

Usage
-----
    from recognition.ensemble import MeterOCREnsemble

    ens = MeterOCREnsemble()
    output = ens.recognize("preprocessed.png", bbox=[120, 80, 300, 100],
                           reading_type="balance_egp")
    print(output)
    # {
    #   "meter_reading": "63.86",
    #   "reading_type": "balance_egp",
    #   "confidence": 0.94,
    #   "image_quality": "good",
    #   "bbox": [120, 80, 300, 100]
    # }
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from recognition.paddle_ocr import OCRResult, PaddleOCRReader
from recognition.easy_ocr import EasyOCRReader

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Quality heuristic
# ---------------------------------------------------------------------------

def _assess_quality(result: OCRResult) -> str:
    """Simple image-quality label based on OCR confidence.

    Returns
    -------
    str
        ``"good"``  if confidence >= 0.80
        ``"fair"``  if confidence >= 0.50
        ``"poor"``  otherwise
    """
    if result.confidence >= 0.80:
        return "good"
    if result.confidence >= 0.50:
        return "fair"
    return "poor"


# ---------------------------------------------------------------------------
# Config loader
# ---------------------------------------------------------------------------

def _load_ensemble_config(config_path: str | Path = "config.yaml") -> dict:
    """Return the ``recognition`` section from config.yaml."""
    defaults = {"primary_engine": "paddleocr"}
    try:
        with open(config_path, encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh) or {}
        return {**defaults, **cfg.get("recognition", {})}
    except FileNotFoundError:
        return defaults


# ---------------------------------------------------------------------------
# Ensemble class
# ---------------------------------------------------------------------------

class MeterOCREnsemble:
    """Dual-engine OCR ensemble for electricity meter reading.

    Parameters
    ----------
    config_path : str | Path
        Path to ``config.yaml``.
    disagree_threshold : float
        Both engines must exceed this confidence for a disagreement to
        be flagged.  Below this threshold, disagreement is expected
        (low-confidence readings are unreliable).
    """

    def __init__(
        self,
        config_path: str | Path = "config.yaml",
        disagree_threshold: float = 0.60,
    ) -> None:
        self._cfg = _load_ensemble_config(config_path)
        self._disagree_threshold = disagree_threshold

        self._paddle = PaddleOCRReader(config_path)
        self._easy = EasyOCRReader(config_path)

    # -- core ---------------------------------------------------------------

    def run_both(
        self, image: np.ndarray | str | Path
    ) -> tuple[OCRResult, OCRResult]:
        """Run both OCR engines on *image* and return their results.

        Returns ``(paddle_result, easy_result)``.
        """
        paddle_res = self._paddle.read_digits(image)
        easy_res = self._easy.read_digits(image)
        return paddle_res, easy_res

    def pick_best(
        self,
        paddle_res: OCRResult,
        easy_res: OCRResult,
    ) -> tuple[OCRResult, bool]:
        """Select the best result and flag disagreement.

        Selection rules (in order):
        1. If one engine returned digits and the other didn't, pick the
           one with digits.
        2. Otherwise pick the one with higher confidence.

        Returns
        -------
        tuple[OCRResult, bool]
            ``(best_result, engines_disagree)``
        """
        paddle_has = bool(paddle_res.digits)
        easy_has = bool(easy_res.digits)

        # one found digits, the other didn't -> prefer the one with digits
        if paddle_has and not easy_has:
            best = paddle_res
        elif easy_has and not paddle_has:
            best = easy_res
        elif paddle_res.confidence >= easy_res.confidence:
            best = paddle_res
        else:
            best = easy_res

        # Disagreement flag
        disagree = False
        if (
            paddle_has
            and easy_has
            and paddle_res.digits != easy_res.digits
            and paddle_res.confidence >= self._disagree_threshold
            and easy_res.confidence >= self._disagree_threshold
        ):
            disagree = True
            logger.warning(
                "ENGINE DISAGREEMENT:  PaddleOCR=%r (%.4f)  vs  EasyOCR=%r (%.4f)",
                paddle_res.digits,
                paddle_res.confidence,
                easy_res.digits,
                easy_res.confidence,
            )

        logger.info(
            "Selected engine: %s  (digits=%r, conf=%.4f, disagree=%s)",
            best.engine,
            best.digits,
            best.confidence,
            disagree,
        )
        return best, disagree

    # -- final output contract ----------------------------------------------

    def recognize(
        self,
        image: np.ndarray | str | Path,
        bbox: list[int] | None = None,
        reading_type: str | None = None,
    ) -> dict[str, Any]:
        """Full recognition pipeline -- produces the module output contract.

        Parameters
        ----------
        image : np.ndarray | str | Path
            Preprocessed meter display image.
        bbox : list[int] | None
            Bounding box ``[x, y, w, h]`` from the detection stage.
            ``None`` if detection is not yet available.
        reading_type : str | None
            Which meter screen was photographed.  Set by the app UI.
            ``"balance_egp"`` or ``"remaining_kwh"``.  Passed through
            to the output contract as-is (does not affect filtering).

        Returns
        -------
        dict
            ``{"meter_reading", "reading_type", "confidence",
            "image_quality", "bbox"}``
        """
        paddle_res, easy_res = self.run_both(image)
        best, disagree = self.pick_best(paddle_res, easy_res)

        output = {
            "meter_reading": best.digits,
            "reading_type": reading_type,
            "confidence": best.confidence,
            "image_quality": _assess_quality(best),
            "bbox": bbox,
        }

        # Attach debug metadata (not part of the public contract, but
        # useful during development / evaluation)
        output["_debug"] = {
            "selected_engine": best.engine,
            "engines_disagree": disagree,
            "paddle": {
                "digits": paddle_res.digits,
                "confidence": paddle_res.confidence,
            },
            "easy": {
                "digits": easy_res.digits,
                "confidence": easy_res.confidence,
            },
        }

        return output

    # -- single-engine convenience ------------------------------------------

    def recognize_paddle(
        self,
        image: np.ndarray | str | Path,
        bbox: list[int] | None = None,
        reading_type: str | None = None,
    ) -> dict[str, Any]:
        """Run PaddleOCR only (primary engine)."""
        res = self._paddle.read_digits(image)
        return {
            "meter_reading": res.digits,
            "reading_type": reading_type,
            "confidence": res.confidence,
            "image_quality": _assess_quality(res),
            "bbox": bbox,
        }

    def recognize_easy(
        self,
        image: np.ndarray | str | Path,
        bbox: list[int] | None = None,
        reading_type: str | None = None,
    ) -> dict[str, Any]:
        """Run EasyOCR only (fallback engine)."""
        res = self._easy.read_digits(image)
        return {
            "meter_reading": res.digits,
            "reading_type": reading_type,
            "confidence": res.confidence,
            "image_quality": _assess_quality(res),
            "bbox": bbox,
        }

"""
pipeline.py — End-to-end preprocessing orchestrator.

Chains:  raw image  →  crop_roi  →  perspective correct  →  enhance
                                                          →  processed output

Usage as a library
------------------
    from preprocessing.pipeline import preprocess

    result = preprocess("photo.jpg", bbox=(120, 80, 300, 100))
    cv2.imwrite("clean.png", result.enhanced)

Usage from the command line
---------------------------
    python -m preprocessing.pipeline --image photo.jpg --bbox 120 80 300 100

    Saves before/after images to ``results/preprocessing_demo/``.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np
import yaml

from preprocessing.crop_roi import crop_roi
from preprocessing.enhance import enhance
from preprocessing.perspective import PerspectiveResult, correct_perspective


# ---------------------------------------------------------------------------
# Configuration loader
# ---------------------------------------------------------------------------

def _load_config(config_path: str | Path = "config.yaml") -> dict:
    """Load the central YAML configuration file.

    Returns the ``preprocessing`` section, falling back to sensible
    defaults if the file is missing or the section is absent.
    """
    defaults: dict = {
        "target_size": [640, 640],
        "apply_clahe": True,
        "clahe_clip_limit": 2.0,
        "clahe_grid_size": [8, 8],
        "adaptive_thresh_block_size": 11,
        "adaptive_thresh_c": 2,
    }
    try:
        with open(config_path, encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh) or {}
        return {**defaults, **cfg.get("preprocessing", {})}
    except FileNotFoundError:
        return defaults


# ---------------------------------------------------------------------------
# Pipeline result
# ---------------------------------------------------------------------------

@dataclass
class PreprocessResult:
    """Container for every intermediate stage of the pipeline.

    Attributes
    ----------
    original : np.ndarray
        The raw input image.
    cropped : np.ndarray
        After ROI cropping.
    perspective : PerspectiveResult
        After perspective correction (check ``.corrected``).
    enhanced : np.ndarray
        Final processed image ready for OCR.
    stages : dict[str, np.ndarray]
        Named dictionary of every stage for easy side-by-side saving.
    """

    original: np.ndarray
    cropped: np.ndarray
    perspective: PerspectiveResult
    enhanced: np.ndarray
    stages: dict[str, np.ndarray] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def preprocess(
    image_path: str | Path | np.ndarray,
    bbox: tuple[int, int, int, int],
    padding: float = 0.05,
    config_path: str | Path = "config.yaml",
) -> PreprocessResult:
    """Run the full preprocessing pipeline on a single image.

    Parameters
    ----------
    image_path : str | Path | np.ndarray
        Path to an image file **or** an already-loaded ``np.ndarray``.
    bbox : tuple[int, int, int, int]
        Bounding box ``(x, y, w, h)`` of the meter display.
    padding : float
        Fractional padding around the bbox (passed to :func:`crop_roi`).
    config_path : str | Path
        Path to the YAML config file.

    Returns
    -------
    PreprocessResult
        Contains every intermediate image and a ``.stages`` dict for
        easy saving / inspection.
    """
    cfg = _load_config(config_path)

    # --- Load image ---
    if isinstance(image_path, np.ndarray):
        original = image_path
    else:
        original = cv2.imread(str(image_path))
        if original is None:
            raise FileNotFoundError(f"Cannot read image: {image_path}")

    # --- Stage 1: Crop ROI ---
    cropped = crop_roi(original, bbox, padding=padding)
    if cropped.size == 0:
        raise ValueError(
            f"Crop produced an empty image for bbox={bbox}. "
            "Check that the bounding box overlaps the image."
        )

    # --- Stage 2: Perspective correction ---
    persp_result = correct_perspective(cropped)

    # --- Stage 3: Enhance ---
    target_size = tuple(cfg["target_size"]) if cfg.get("target_size") else None
    enhanced = enhance(
        persp_result.image,
        target_size=target_size,
        apply_clahe=cfg.get("apply_clahe", True),
        clahe_clip_limit=cfg.get("clahe_clip_limit", 2.0),
        clahe_grid_size=tuple(cfg.get("clahe_grid_size", (8, 8))),
        thresh_mode="adaptive",
        thresh_block_size=cfg.get("adaptive_thresh_block_size", 11),
        thresh_c=cfg.get("adaptive_thresh_c", 2),
    )

    stages = {
        "1_original": original,
        "2_cropped": cropped,
        "3_perspective": persp_result.image,
        "4_enhanced": enhanced,
    }

    return PreprocessResult(
        original=original,
        cropped=cropped,
        perspective=persp_result,
        enhanced=enhanced,
        stages=stages,
    )


def save_stages(
    result: PreprocessResult,
    output_dir: str | Path = "results/preprocessing_demo",
    prefix: str = "sample",
) -> list[str]:
    """Save every pipeline stage as a separate image for visual inspection.

    Returns the list of written file paths.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    written: list[str] = []
    for name, img in result.stages.items():
        path = out / f"{prefix}_{name}.png"
        cv2.imwrite(str(path), img)
        written.append(str(path))
        print(f"  [OK] saved  {path}")

    return written


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Run the preprocessing pipeline on a sample image.",
    )
    p.add_argument(
        "--image", required=True, help="Path to a meter photo."
    )
    p.add_argument(
        "--bbox",
        nargs=4,
        type=int,
        metavar=("X", "Y", "W", "H"),
        required=True,
        help="Bounding box of the meter display: x y w h",
    )
    p.add_argument(
        "--padding",
        type=float,
        default=0.05,
        help="Fractional padding around the bbox (default 0.05).",
    )
    p.add_argument(
        "--output-dir",
        default="results/preprocessing_demo",
        help="Directory for before/after images.",
    )
    p.add_argument(
        "--config",
        default="config.yaml",
        help="Path to config.yaml.",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()

    print(f"\n{'='*60}")
    print("  Preprocessing Pipeline -- Demo Run")
    print(f"{'='*60}")
    print(f"  Image : {args.image}")
    print(f"  BBox  : {args.bbox}")
    print(f"  Pad   : {args.padding}")
    print(f"  Output: {args.output_dir}\n")

    result = preprocess(
        image_path=args.image,
        bbox=tuple(args.bbox),
        padding=args.padding,
        config_path=args.config,
    )

    print(f"  Perspective corrected: {result.perspective.corrected}")
    print(f"  Enhanced shape       : {result.enhanced.shape}\n")

    saved = save_stages(result, output_dir=args.output_dir)
    print(f"\n  >> {len(saved)} stage images saved to {args.output_dir}/\n")


if __name__ == "__main__":
    main()

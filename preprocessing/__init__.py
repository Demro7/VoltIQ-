"""Preprocessing module — image enhancement, perspective correction, and ROI cropping.

Public API
----------
- ``crop_roi``              — crop a bounding-box region with padding
- ``correct_perspective``   — auto-detect and warp skewed displays
- ``enhance``               — grayscale + CLAHE + threshold pipeline
- ``preprocess``            — full orchestrated pipeline (crop → perspective → enhance)
"""

from preprocessing.crop_roi import crop_roi
from preprocessing.enhance import enhance, reduce_glare, threshold, to_grayscale
from preprocessing.perspective import PerspectiveResult, correct_perspective
from preprocessing.pipeline import PreprocessResult, preprocess, save_stages

__all__ = [
    "crop_roi",
    "correct_perspective",
    "PerspectiveResult",
    "enhance",
    "reduce_glare",
    "threshold",
    "to_grayscale",
    "preprocess",
    "PreprocessResult",
    "save_stages",
]

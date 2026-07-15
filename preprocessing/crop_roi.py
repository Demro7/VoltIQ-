"""
crop_roi.py — Crop the meter display region from a full image using the
detected bounding box [x, y, w, h].

The padding margin lets us include a few extra pixels of context around
the detected display, which helps OCR accuracy.  If the padded box would
extend past the image edge, we clamp it to valid bounds instead of
raising an error.
"""

import numpy as np


def crop_roi(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    padding: float = 0.05,
) -> np.ndarray:
    """Crop a region of interest from *image* given a bounding box.

    Parameters
    ----------
    image : np.ndarray
        Source image (H×W×C or H×W grayscale).
    bbox : tuple[int, int, int, int]
        Bounding box as ``(x, y, w, h)`` where ``(x, y)`` is the
        top-left corner.
    padding : float
        Fractional padding added around the bbox.  ``0.05`` means 5 %
        of the box width/height is added on each side.

    Returns
    -------
    np.ndarray
        Cropped image region.  Returns an empty array if the resulting
        crop has zero area (degenerate bbox).

    Raises
    ------
    ValueError
        If *bbox* contains negative width or height.
    """
    x, y, w, h = bbox

    if w < 0 or h < 0:
        raise ValueError(f"bbox width/height must be >= 0, got w={w}, h={h}")

    img_h, img_w = image.shape[:2]

    # --- compute padded coordinates ---
    pad_x = int(w * padding)
    pad_y = int(h * padding)

    x1 = max(0, x - pad_x)
    y1 = max(0, y - pad_y)
    x2 = min(img_w, x + w + pad_x)
    y2 = min(img_h, y + h + pad_y)

    # Degenerate crop (zero area) — return empty array rather than crash
    if x2 <= x1 or y2 <= y1:
        return np.empty((0, 0, 3), dtype=image.dtype)

    return image[y1:y2, x1:x2].copy()

"""
perspective.py — Correct perspective distortion / skew in cropped meter
display images to improve OCR accuracy.

Strategy
--------
1.  Convert to grayscale → blur → Canny edge detection.
2.  Find contours and look for the largest 4-point polygon
    (the LCD display bezel / frame).
3.  If a valid quadrilateral is found, warp it to a flat rectangle with
    ``cv2.getPerspectiveTransform``.
4.  If no quadrilateral is found, return the original image untouched
    together with a ``corrected=False`` flag — never crash.
"""

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class PerspectiveResult:
    """Wrapper returned by :func:`correct_perspective`.

    Attributes
    ----------
    image : np.ndarray
        The (possibly corrected) image.
    corrected : bool
        ``True`` if perspective correction was actually applied.
    corners : np.ndarray | None
        The four corner points used for warping, or ``None`` if
        correction was skipped.
    """

    image: np.ndarray
    corrected: bool
    corners: np.ndarray | None = None


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _order_corners(pts: np.ndarray) -> np.ndarray:
    """Sort four points into [top-left, top-right, bottom-right, bottom-left].

    Uses the sum and difference of (x, y) coordinates — a standard trick
    that works regardless of rotation.
    """
    rect = np.zeros((4, 2), dtype=np.float32)
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()

    rect[0] = pts[np.argmin(s)]   # top-left      → smallest  x+y
    rect[2] = pts[np.argmax(s)]   # bottom-right   → largest   x+y
    rect[1] = pts[np.argmin(d)]   # top-right      → smallest  x-y
    rect[3] = pts[np.argmax(d)]   # bottom-left    → largest   x-y
    return rect


def _find_display_quad(
    image: np.ndarray,
    min_area_ratio: float = 0.15,
) -> np.ndarray | None:
    """Try to find the largest quadrilateral contour in *image*.

    Parameters
    ----------
    image : np.ndarray
        BGR or grayscale image (the cropped ROI).
    min_area_ratio : float
        The candidate quadrilateral must cover at least this fraction of
        the total image area to be considered valid.  Prevents tiny
        false-positive contours from triggering a warp.

    Returns
    -------
    np.ndarray | None
        Ordered corner points ``(4, 2)`` or ``None`` if nothing found.
    """
    gray = (
        cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        if len(image.shape) == 3
        else image.copy()
    )

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    # dilate to close small gaps in edge map
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    edges = cv2.dilate(edges, kernel, iterations=1)

    contours, _ = cv2.findContours(
        edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    if not contours:
        return None

    img_area = image.shape[0] * image.shape[1]

    # sort contours by area (largest first)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < img_area * min_area_ratio:
            break  # remaining are even smaller → stop

        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)

        if len(approx) == 4:
            return _order_corners(approx.reshape(4, 2))

    return None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def correct_perspective(
    image: np.ndarray,
    corners: np.ndarray | None = None,
    min_area_ratio: float = 0.15,
) -> PerspectiveResult:
    """Apply perspective correction to *image*.

    Parameters
    ----------
    image : np.ndarray
        Input image (BGR or grayscale).
    corners : np.ndarray | None
        Explicit four corner points ``(4, 2)`` in order
        [TL, TR, BR, BL].  If ``None``, the function will try to
        auto-detect them via contour analysis.
    min_area_ratio : float
        Passed to :func:`_find_display_quad` when auto-detecting.

    Returns
    -------
    PerspectiveResult
        Always contains a usable ``.image``; check ``.corrected`` to
        know whether a warp was performed.
    """
    if image.size == 0:
        return PerspectiveResult(image=image, corrected=False)

    if corners is None:
        corners = _find_display_quad(image, min_area_ratio=min_area_ratio)

    if corners is None:
        return PerspectiveResult(image=image, corrected=False)

    corners = corners.astype(np.float32)

    # Compute destination rectangle dimensions from corner distances
    width_top = np.linalg.norm(corners[1] - corners[0])
    width_bot = np.linalg.norm(corners[2] - corners[3])
    height_left = np.linalg.norm(corners[3] - corners[0])
    height_right = np.linalg.norm(corners[2] - corners[1])

    dst_w = int(max(width_top, width_bot))
    dst_h = int(max(height_left, height_right))

    if dst_w <= 0 or dst_h <= 0:
        return PerspectiveResult(image=image, corrected=False)

    dst_pts = np.array(
        [[0, 0], [dst_w - 1, 0], [dst_w - 1, dst_h - 1], [0, dst_h - 1]],
        dtype=np.float32,
    )

    matrix = cv2.getPerspectiveTransform(corners, dst_pts)
    warped = cv2.warpPerspective(image, matrix, (dst_w, dst_h))

    return PerspectiveResult(image=warped, corrected=True, corners=corners)

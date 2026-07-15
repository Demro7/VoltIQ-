"""
enhance.py — Image enhancement for 7-segment LCD displays.

Handles:
- Grayscale conversion + resize / normalize
- Otsu thresholding  (global, good for uniform lighting)
- Adaptive thresholding  (local, better for uneven LCD illumination)
- Glare / specular-reflection reduction via CLAHE on the L-channel

All functions accept and return ``np.ndarray`` images so they compose
freely in the pipeline.
"""

import cv2
import numpy as np


# ---------------------------------------------------------------------------
# Grayscale / resize / normalize
# ---------------------------------------------------------------------------

def to_grayscale(image: np.ndarray) -> np.ndarray:
    """Convert a BGR image to single-channel grayscale.

    If the image is already single-channel it is returned as-is.
    """
    if len(image.shape) == 2 or image.shape[2] == 1:
        return image
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def resize_image(
    image: np.ndarray,
    target_size: tuple[int, int] = (640, 640),
    keep_aspect: bool = True,
) -> np.ndarray:
    """Resize *image* to *target_size* ``(width, height)``.

    Parameters
    ----------
    image : np.ndarray
        Input image.
    target_size : tuple[int, int]
        Desired ``(width, height)``.
    keep_aspect : bool
        If ``True``, scale so the longer side matches the target and pad
        the shorter side with black pixels (letterbox).  If ``False``,
        stretch to fill.
    """
    tw, th = target_size

    if not keep_aspect:
        return cv2.resize(image, (tw, th), interpolation=cv2.INTER_AREA)

    h, w = image.shape[:2]
    scale = min(tw / w, th / h)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)

    # letterbox: center the resized image on a black canvas
    canvas = np.zeros((th, tw) + image.shape[2:], dtype=image.dtype)
    y_off = (th - new_h) // 2
    x_off = (tw - new_w) // 2
    canvas[y_off : y_off + new_h, x_off : x_off + new_w] = resized
    return canvas


def normalize(image: np.ndarray) -> np.ndarray:
    """Min-max normalize pixel values to the 0-255 range.

    Useful after operations that may shift the intensity distribution
    (e.g. subtraction-based glare removal).
    """
    if image.max() == image.min():
        return np.zeros_like(image)
    norm = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)  # type: ignore[arg-type]
    return norm.astype(np.uint8)


# ---------------------------------------------------------------------------
# Thresholding
# ---------------------------------------------------------------------------

def threshold_otsu(image: np.ndarray) -> np.ndarray:
    """Global Otsu thresholding on a grayscale image.

    Best when the display has fairly uniform lighting and high contrast.
    """
    gray = to_grayscale(image)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary


def threshold_adaptive(
    image: np.ndarray,
    block_size: int = 11,
    c: int = 2,
) -> np.ndarray:
    """Local adaptive thresholding on a grayscale image.

    Better than Otsu when the LCD has uneven illumination (shadows,
    partial glare, curved screen).

    Parameters
    ----------
    block_size : int
        Size of the neighbourhood area (must be odd and > 1).
    c : int
        Constant subtracted from the neighbourhood mean.
    """
    gray = to_grayscale(image)
    binary = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        block_size,
        c,
    )
    return binary


def threshold(
    image: np.ndarray,
    mode: str = "adaptive",
    block_size: int = 11,
    c: int = 2,
) -> np.ndarray:
    """Dispatch to the requested thresholding mode.

    Parameters
    ----------
    mode : str
        ``"otsu"`` or ``"adaptive"``.
    """
    if mode == "otsu":
        return threshold_otsu(image)
    if mode == "adaptive":
        return threshold_adaptive(image, block_size=block_size, c=c)
    raise ValueError(f"Unknown threshold mode: {mode!r}  (use 'otsu' or 'adaptive')")


# ---------------------------------------------------------------------------
# Glare / reflection reduction
# ---------------------------------------------------------------------------

def reduce_glare(
    image: np.ndarray,
    clip_limit: float = 2.0,
    grid_size: tuple[int, int] = (8, 8),
) -> np.ndarray:
    """Reduce specular reflections from flash photography on LCD screens.

    Uses CLAHE (Contrast Limited Adaptive Histogram Equalization) on the
    L-channel of the LAB colour space.  This evens out hot-spots caused
    by flash glare without destroying digit contrast.

    Parameters
    ----------
    clip_limit : float
        CLAHE contrast clipping limit.  Higher → more equalisation.
    grid_size : tuple[int, int]
        Tile grid size for CLAHE.
    """
    # If already grayscale, apply CLAHE directly
    if len(image.shape) == 2 or image.shape[2] == 1:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        return clahe.apply(image if len(image.shape) == 2 else image[:, :, 0])

    # Work in LAB so we only touch luminance, preserving colour
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
    l_channel = clahe.apply(l_channel)

    merged = cv2.merge([l_channel, a_channel, b_channel])
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


# ---------------------------------------------------------------------------
# Convenience: full enhancement pass
# ---------------------------------------------------------------------------

def enhance(
    image: np.ndarray,
    target_size: tuple[int, int] | None = None,
    apply_clahe: bool = True,
    clahe_clip_limit: float = 2.0,
    clahe_grid_size: tuple[int, int] = (8, 8),
    thresh_mode: str = "adaptive",
    thresh_block_size: int = 11,
    thresh_c: int = 2,
) -> np.ndarray:
    """Run the full enhancement sequence on a single image.

    Order: glare reduction → grayscale → resize → threshold → normalize.

    Returns a clean, binary (or near-binary) image optimised for OCR.
    """
    result = image.copy()

    # 1. Glare reduction (operates on colour image)
    if apply_clahe:
        result = reduce_glare(result, clip_limit=clahe_clip_limit, grid_size=clahe_grid_size)

    # 2. Grayscale
    result = to_grayscale(result)

    # 3. Resize (optional — caller may not want it)
    if target_size is not None:
        result = resize_image(result, target_size=target_size, keep_aspect=True)

    # 4. Threshold
    result = threshold(result, mode=thresh_mode, block_size=thresh_block_size, c=thresh_c)

    # 5. Normalize
    result = normalize(result)

    return result

"""
demo.py -- End-to-end demonstration of the Smart Electricity Meter Reader.

Runs the full CV pipeline on a single meter photo:
  Preprocessing  ->  PaddleOCR Recognition  ->  JSON Output Contract

Usage
-----
    python demo.py --image path/to/photo.jpg
    python demo.py --image path/to/photo.jpg --reading_type balance_egp
    python demo.py --image path/to/photo.jpg --bbox 120 80 300 100

If --bbox is omitted, the entire image is treated as the meter display
(useful when detection is not yet available or the photo is already
cropped to the display).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = str(Path(__file__).resolve().parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import cv2

OUTPUT_DIR = "results/demo_output"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _print_header(args: argparse.Namespace) -> None:
    print()
    print("=" * 62)
    print("   Smart Electricity Meter Reader -- Demo")
    print("=" * 62)
    print(f"   Image        : {args.image}")
    print(f"   BBox         : {args.bbox if args.bbox else 'full image (auto)'}")
    print(f"   Reading type : {args.reading_type or 'not specified'}")
    print(f"   Output dir   : {OUTPUT_DIR}")
    print("=" * 62)


def _quality_label(confidence: float) -> str:
    if confidence >= 0.80:
        return "good"
    if confidence >= 0.50:
        return "fair"
    return "poor"


# ---------------------------------------------------------------------------
# Pipeline steps
# ---------------------------------------------------------------------------

def step_preprocess(image_path: str, bbox: tuple[int, int, int, int] | None):
    """Run preprocessing and save intermediate stages."""
    from preprocessing.pipeline import preprocess, save_stages

    # Load image to determine dimensions for auto-bbox
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Cannot read image: {image_path}")

    if bbox is None:
        # No bbox provided -- use the entire image
        h, w = img.shape[:2]
        bbox = (0, 0, w, h)
        print("\n   [INFO] No --bbox provided; using entire image as ROI")

    print(f"\n   >> Step 1: Preprocessing")
    print(f"      Image size : {img.shape[1]}x{img.shape[0]}")
    print(f"      BBox       : x={bbox[0]}, y={bbox[1]}, w={bbox[2]}, h={bbox[3]}")

    result = preprocess(image_path=image_path, bbox=bbox)

    print(f"      Cropped    : {result.cropped.shape[1]}x{result.cropped.shape[0]}")
    print(f"      Perspective: {'corrected' if result.perspective.corrected else 'skipped (no quad found)'}")
    print(f"      Enhanced   : {result.enhanced.shape[1]}x{result.enhanced.shape[0]}")

    # Save stages
    print(f"\n      Saving intermediate images to {OUTPUT_DIR}/")
    saved = save_stages(result, output_dir=OUTPUT_DIR, prefix="demo")
    print(f"      {len(saved)} stage images saved")

    return result, bbox


def step_recognize(preprocess_result, bbox, reading_type):
    """Run PaddleOCR on the enhanced image, falling back to grayscale perspective if dot is lost."""
    from recognition.paddle_ocr import PaddleOCRReader, read_digits_with_fallback

    print(f"\n   >> Step 2: OCR Recognition (PaddleOCR)")

    reader = PaddleOCRReader(use_gpu=False)
    ocr_result = read_digits_with_fallback(
        reader=reader,
        enhanced_image=preprocess_result.enhanced,
        perspective_image=preprocess_result.perspective.image,
    )

    print(f"      Raw digits : {ocr_result.digits!r}")
    print(f"      Confidence : {ocr_result.confidence:.4f}")

    # Build the output contract
    bbox_list = list(bbox) if bbox else None
    output = {
        "meter_reading": ocr_result.digits,
        "reading_type": reading_type,
        "confidence": ocr_result.confidence,
        "image_quality": _quality_label(ocr_result.confidence),
        "bbox": bbox_list,
    }

    return output


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Smart Electricity Meter Reader -- end-to-end demo.",
    )
    p.add_argument(
        "--image",
        required=True,
        help="Path to a meter photo.",
    )
    p.add_argument(
        "--bbox",
        nargs=4,
        type=int,
        metavar=("X", "Y", "W", "H"),
        default=None,
        help="Bounding box of the meter display (x y w h). "
        "If omitted, the entire image is used.",
    )
    p.add_argument(
        "--reading_type",
        choices=["balance_egp", "remaining_kwh"],
        default=None,
        help="Which meter screen is being read.",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()

    _print_header(args)

    try:
        # --- Step 1: Preprocess ---
        bbox_tuple = tuple(args.bbox) if args.bbox else None
        preprocess_result, used_bbox = step_preprocess(args.image, bbox_tuple)

        # --- Step 2: Recognize ---
        output = step_recognize(
            preprocess_result,
            used_bbox,
            args.reading_type,
        )

        # --- Final output ---
        print("\n" + "=" * 62)
        print("   FINAL OUTPUT (module contract)")
        print("=" * 62)
        # Pretty-print without _debug keys -- clean for the jury
        print(json.dumps(output, indent=2, ensure_ascii=False))
        print()

        # Also save the JSON to a file
        out_path = Path(OUTPUT_DIR) / "result.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dumps(output, indent=2, ensure_ascii=False)
            f.write(json.dumps(output, indent=2, ensure_ascii=False))
        print(f"   [OK] Result JSON saved to {out_path}")
        print()

    except FileNotFoundError as e:
        print(f"\n   [ERROR] File not found: {e}")
        print("   Check the --image path and try again.")
        sys.exit(1)

    except ImportError as e:
        print(f"\n   [ERROR] Missing dependency: {e}")
        print("   Install with:  pip install -r requirements.txt")
        sys.exit(1)

    except Exception as e:
        print(f"\n   [ERROR] {type(e).__name__}: {e}")
        print("   Something went wrong. Check the image path and bbox values.")
        sys.exit(1)


if __name__ == "__main__":
    main()

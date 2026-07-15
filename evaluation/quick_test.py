"""
quick_test.py -- Batch validation: run the full pipeline on a folder of
images with known ground-truth readings.

Reads a CSV with columns: image_path, x, y, w, h, ground_truth
Runs preprocessing + PaddleOCR on each, prints a results table.

Usage
-----
    python -m evaluation.quick_test
    python -m evaluation.quick_test --dataset data/quick_test.csv
    python -m evaluation.quick_test --dataset data/quick_test.csv --save
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from evaluation.metrics import batch_cer, character_error_rate, sequence_accuracy
from preprocessing.pipeline import preprocess
from recognition.paddle_ocr import PaddleOCRReader


# ---------------------------------------------------------------------------
# Dataset loader
# ---------------------------------------------------------------------------

def load_dataset(csv_path: str | Path) -> list[dict]:
    """Load the quick-test CSV.

    Expected columns: image_path, x, y, w, h, ground_truth
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        print(f"[ERROR] Dataset not found: {csv_path}")
        print(f"        Create it from the template at data/quick_test.csv")
        sys.exit(1)

    required = {"image_path", "x", "y", "w", "h", "ground_truth"}
    rows: list[dict] = []

    with open(csv_path, encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or not required.issubset(set(reader.fieldnames)):
            print(f"[ERROR] CSV must have columns: {', '.join(sorted(required))}")
            print(f"        Found: {reader.fieldnames}")
            sys.exit(1)

        for row in reader:
            if not row.get("image_path", "").strip():
                continue
            rows.append(row)

    if not rows:
        print("[ERROR] Dataset is empty")
        sys.exit(1)

    return rows


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run_quick_test(
    dataset: list[dict],
    reader: PaddleOCRReader,
) -> list[dict]:
    """Run the full pipeline on each image and compare to ground truth."""
    results: list[dict] = []

    for i, row in enumerate(dataset, 1):
        img_path = row["image_path"].strip()
        gt = row["ground_truth"].strip()
        bbox = (
            int(row["x"]),
            int(row["y"]),
            int(row["w"]),
            int(row["h"]),
        )

        try:
            # Step 1: Preprocess
            prep = preprocess(image_path=img_path, bbox=bbox)

            # Step 2: OCR on the enhanced image
            ocr_result = reader.read_digits(prep.enhanced)
            predicted = ocr_result.digits
            confidence = ocr_result.confidence

        except Exception as e:
            predicted = f"ERROR: {e}"
            confidence = 0.0

        cer = character_error_rate(predicted, gt)
        match = predicted == gt

        results.append({
            "index": i,
            "image": Path(img_path).name,
            "bbox": f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}",
            "ground_truth": gt,
            "predicted": predicted,
            "confidence": round(confidence, 4),
            "cer": round(cer, 4),
            "match": match,
        })

    return results


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def print_results(results: list[dict]) -> None:
    """Print a compact results table."""
    print()
    print(
        f"  {'#':>3}  {'Image':<28}  {'Predicted':>12}  {'GT':>12}"
        f"  {'Match':>5}  {'CER':>6}  {'Conf':>6}"
    )
    print("  " + "-" * 83)

    for r in results:
        match_str = "YES" if r["match"] else "NO"
        pred_display = r["predicted"][:12]  # truncate long error strings
        print(
            f"  {r['index']:>3}  {r['image']:<28}  {pred_display:>12}"
            f"  {r['ground_truth']:>12}  {match_str:>5}  {r['cer']:>6.4f}"
            f"  {r['confidence']:>6.4f}"
        )

    # Aggregate
    valid = [r for r in results if not r["predicted"].startswith("ERROR")]
    pairs = [(r["predicted"], r["ground_truth"]) for r in valid]
    mean_cer = batch_cer(pairs)
    seq_acc = sequence_accuracy(pairs)
    avg_conf = (
        sum(r["confidence"] for r in valid) / len(valid)
        if valid else 0.0
    )

    print("  " + "-" * 83)
    print(f"  Total samples    : {len(results)}")
    print(f"  Errors           : {len(results) - len(valid)}")
    print(f"  Exact matches    : {sum(1 for r in valid if r['match'])}/{len(valid)}")
    print(f"  Sequence Accuracy: {seq_acc:.4f}  ({seq_acc * 100:.1f}%)")
    print(f"  Mean CER         : {mean_cer:.4f}")
    print(f"  Mean Confidence  : {avg_conf:.4f}")
    print()


def save_results(results: list[dict], output_path: str | Path) -> None:
    """Save results to CSV."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["index", "image", "bbox", "ground_truth", "predicted",
                  "confidence", "cer", "match"]

    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"  [OK] Results saved to {out}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Quick batch validation of the full meter-reading pipeline.",
    )
    p.add_argument(
        "--dataset",
        default="data/quick_test.csv",
        help="CSV with image_path, x, y, w, h, ground_truth",
    )
    p.add_argument(
        "--save",
        action="store_true",
        help="Save results to results/quick_test_results.csv",
    )
    p.add_argument(
        "--output",
        default="results/quick_test_results.csv",
        help="Output CSV path (used with --save).",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()

    print("=" * 60)
    print("  Quick Test -- Batch Pipeline Validation")
    print("=" * 60)
    print(f"  Dataset: {args.dataset}")

    dataset = load_dataset(args.dataset)
    print(f"  Samples: {len(dataset)}")

    reader = PaddleOCRReader(use_gpu=False)

    results = run_quick_test(dataset, reader)
    print_results(results)

    if args.save:
        save_results(results, args.output)


if __name__ == "__main__":
    main()

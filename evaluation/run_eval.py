"""
run_eval.py -- End-to-end evaluation runner (PaddleOCR only).

Loads a CSV of {image_path, ground_truth} pairs, runs each through
PaddleOCR, computes CER and Sequence Accuracy, prints a results table,
and saves everything to results/eval_results.csv.

Usage
-----
    python -m evaluation.run_eval
    python -m evaluation.run_eval --dataset data/eval_dataset.csv
    python -m evaluation.run_eval --dataset data/eval_dataset.csv --output results/eval_results.csv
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
from recognition.paddle_ocr import PaddleOCRReader


# ---------------------------------------------------------------------------
# Dataset loader
# ---------------------------------------------------------------------------

def load_dataset(csv_path: str | Path) -> list[dict[str, str]]:
    """Load the evaluation dataset CSV.

    Expected columns: ``image_path``, ``ground_truth``

    Returns a list of dicts, one per row.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        print(f"[ERROR] Dataset file not found: {csv_path}")
        print("        Create it from the template at data/eval_dataset.csv")
        sys.exit(1)

    rows: list[dict[str, str]] = []
    with open(csv_path, encoding="utf-8") as fh:
        reader = csv.DictReader(fh)

        # Validate columns
        if reader.fieldnames is None or not {
            "image_path",
            "ground_truth",
        }.issubset(set(reader.fieldnames)):
            print(
                "[ERROR] CSV must have columns: image_path, ground_truth"
            )
            print(f"        Found: {reader.fieldnames}")
            sys.exit(1)

        for row in reader:
            # Skip blank rows
            if not row.get("image_path", "").strip():
                continue
            rows.append(row)

    if not rows:
        print("[ERROR] Dataset is empty (no data rows)")
        sys.exit(1)

    return rows


# ---------------------------------------------------------------------------
# Evaluation runner
# ---------------------------------------------------------------------------

def run_evaluation(
    dataset: list[dict[str, str]],
    reader: PaddleOCRReader,
) -> list[dict]:
    """Run PaddleOCR on each image and compare to ground truth.

    Returns a list of per-sample result dicts.
    """
    results: list[dict] = []

    for i, row in enumerate(dataset, 1):
        img_path = row["image_path"].strip()
        gt = row["ground_truth"].strip()

        # Run PaddleOCR
        ocr_result = reader.read_digits(img_path)
        predicted = ocr_result.digits
        confidence = ocr_result.confidence

        # Compute per-sample CER
        cer = character_error_rate(predicted, gt)
        match = predicted == gt

        results.append(
            {
                "index": i,
                "image": Path(img_path).name,
                "image_path": img_path,
                "ground_truth": gt,
                "predicted": predicted,
                "confidence": round(confidence, 4),
                "cer": round(cer, 4),
                "match": match,
            }
        )

    return results


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def print_results_table(results: list[dict]) -> None:
    """Print a formatted results table to stdout."""
    # Header
    print()
    print(
        f"  {'#':>3}  {'Image':<30}  {'Predicted':>12}  {'GT':>12}"
        f"  {'Match':>5}  {'CER':>6}  {'Conf':>6}"
    )
    print("  " + "-" * 85)

    for r in results:
        match_str = "YES" if r["match"] else "NO"
        print(
            f"  {r['index']:>3}  {r['image']:<30}  {r['predicted']:>12}"
            f"  {r['ground_truth']:>12}  {match_str:>5}  {r['cer']:>6.4f}"
            f"  {r['confidence']:>6.4f}"
        )

    # Aggregate summary
    pairs = [(r["predicted"], r["ground_truth"]) for r in results]
    mean_cer = batch_cer(pairs)
    seq_acc = sequence_accuracy(pairs)
    avg_conf = (
        sum(r["confidence"] for r in results) / len(results)
        if results
        else 0.0
    )

    print("  " + "-" * 85)
    print(f"  {'SUMMARY':>3}")
    print(f"    Total samples   : {len(results)}")
    print(f"    Exact matches   : {sum(1 for r in results if r['match'])}/{len(results)}")
    print(f"    Sequence Acc    : {seq_acc:.4f}  ({seq_acc * 100:.1f}%)")
    print(f"    Mean CER        : {mean_cer:.4f}")
    print(f"    Mean Confidence : {avg_conf:.4f}")
    print()


def save_results_csv(
    results: list[dict],
    output_path: str | Path,
) -> None:
    """Save per-sample results to a CSV file."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "index",
        "image",
        "image_path",
        "ground_truth",
        "predicted",
        "confidence",
        "cer",
        "match",
    ]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Append summary row
    pairs = [(r["predicted"], r["ground_truth"]) for r in results]
    with open(out, "a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([])
        writer.writerow(["# SUMMARY"])
        writer.writerow(["Total samples", len(results)])
        writer.writerow(["Sequence Accuracy", f"{sequence_accuracy(pairs):.4f}"])
        writer.writerow(["Mean CER", f"{batch_cer(pairs):.4f}"])

    print(f"  [OK] Results saved to {out}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Evaluate PaddleOCR on a labelled meter-image dataset.",
    )
    p.add_argument(
        "--dataset",
        default="data/eval_dataset.csv",
        help="Path to the evaluation CSV (default: data/eval_dataset.csv).",
    )
    p.add_argument(
        "--output",
        default="results/eval_results.csv",
        help="Where to save per-sample results (default: results/eval_results.csv).",
    )
    p.add_argument(
        "--use-gpu",
        action="store_true",
        default=False,
        help="Use GPU for PaddleOCR inference (default: CPU).",
    )
    return p


def main() -> None:
    args = _build_parser().parse_args()

    print("=" * 60)
    print("  PaddleOCR Evaluation Runner")
    print("=" * 60)
    print(f"  Dataset : {args.dataset}")
    print(f"  Output  : {args.output}")
    print(f"  GPU     : {args.use_gpu}")

    # Load dataset
    dataset = load_dataset(args.dataset)
    print(f"  Samples : {len(dataset)}")

    # Init reader
    reader = PaddleOCRReader(use_gpu=args.use_gpu)

    # Run evaluation
    results = run_evaluation(dataset, reader)

    # Output
    print_results_table(results)
    save_results_csv(results, args.output)


if __name__ == "__main__":
    main()

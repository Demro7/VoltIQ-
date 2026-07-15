"""
metrics.py -- Character Error Rate (CER) and Sequence Accuracy.

Both metrics work on string pairs (predicted vs. ground truth).
No external dependencies -- Levenshtein distance is computed with a
standard dynamic-programming table.

Usage
-----
    from evaluation.metrics import character_error_rate, sequence_accuracy

    cer = character_error_rate("04521", "04531")   # 0.2
    acc = sequence_accuracy(
        [("04521", "04521"), ("123", "128")],
    )                                                # 0.5
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# Levenshtein distance (pure-Python DP)
# ---------------------------------------------------------------------------

def _levenshtein(s: str, t: str) -> int:
    """Compute the Levenshtein (edit) distance between strings *s* and *t*.

    Operations: insert, delete, substitute -- each costs 1.
    """
    n, m = len(s), len(t)

    # Optimisation: short-circuit trivial cases
    if n == 0:
        return m
    if m == 0:
        return n

    # Use two-row DP to save memory (O(min(n,m)) space)
    if n > m:
        s, t = t, s
        n, m = m, n

    prev = list(range(n + 1))
    curr = [0] * (n + 1)

    for j in range(1, m + 1):
        curr[0] = j
        for i in range(1, n + 1):
            cost = 0 if s[i - 1] == t[j - 1] else 1
            curr[i] = min(
                prev[i] + 1,       # deletion
                curr[i - 1] + 1,   # insertion
                prev[i - 1] + cost,  # substitution
            )
        prev, curr = curr, prev

    return prev[n]


# ---------------------------------------------------------------------------
# Public metrics
# ---------------------------------------------------------------------------

def character_error_rate(predicted: str, ground_truth: str) -> float:
    """Compute Character Error Rate between a single predicted/GT pair.

    CER = levenshtein(predicted, ground_truth) / len(ground_truth)

    Parameters
    ----------
    predicted : str
        The OCR-predicted string.
    ground_truth : str
        The true reading.

    Returns
    -------
    float
        CER value.  0.0 = perfect match.
        Returns 0.0 if both strings are empty.
        Returns 1.0 if ground_truth is empty but predicted is not
        (avoids division by zero).
    """
    if len(ground_truth) == 0:
        return 0.0 if len(predicted) == 0 else 1.0

    dist = _levenshtein(predicted, ground_truth)
    return dist / len(ground_truth)


def sequence_accuracy(
    pairs: list[tuple[str, str]],
) -> float:
    """Compute exact-match Sequence Accuracy across a batch.

    Parameters
    ----------
    pairs : list[tuple[str, str]]
        Each element is ``(predicted, ground_truth)``.

    Returns
    -------
    float
        Fraction of pairs where predicted == ground_truth.
        Returns 0.0 if the list is empty.
    """
    if not pairs:
        return 0.0

    matches = sum(1 for pred, gt in pairs if pred == gt)
    return matches / len(pairs)


def batch_cer(
    pairs: list[tuple[str, str]],
) -> float:
    """Compute mean CER across a batch of (predicted, ground_truth) pairs.

    Returns 0.0 if the list is empty.
    """
    if not pairs:
        return 0.0

    cers = [character_error_rate(pred, gt) for pred, gt in pairs]
    return sum(cers) / len(cers)

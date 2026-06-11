"""Data quality scoring for LCA stage inventories.

Adapts carbonsuitenew's data-quality concept (modules/data_quality.py) to the
product-level stage model and the A/B/C/D grading defined in GUIDELINES.md §5.5.
A low grade signals low confidence in any downstream CBAM declaration.
"""
from __future__ import annotations


def score_data_quality(stages: list[dict]) -> dict:
    """Score an inventory 0–100 and assign an A/B/C/D grade."""
    total = len(stages)
    if total == 0:
        return {"score": 0, "total_stages": 0, "issues": [], "grade": "D"}

    issues: list[str] = []
    missing = sum(1 for s in stages if not s.get("emission_factor"))
    negatives = sum(1 for s in stages if (s.get("amount") or 0) < 0)
    no_source = sum(1 for s in stages if not s.get("ef_source"))
    estimated = sum(1 for s in stages if s.get("data_type") == "estimated")

    if missing:
        issues.append(f"{missing} stage(s) missing emission factor")
    if negatives:
        issues.append(f"{negatives} stage(s) with negative amounts")
    if no_source:
        issues.append(f"{no_source} stage(s) missing factor source")
    if estimated:
        issues.append(f"{estimated} stage(s) using estimated data")

    score = max(
        0,
        100 - (missing * 20) - (negatives * 15) - (no_source * 10) - (estimated * 5),
    )

    grade = "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D"

    return {
        "score": score,
        "total_stages": total,
        "issues": issues,
        "grade": grade,
    }

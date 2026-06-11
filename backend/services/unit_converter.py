"""Unit conversion to canonical units.

Migrated from carbonsuitenew (modules/unit_conversion.py). Converting an amount
to its canonical unit scales the emission factor inversely so the resulting
CO2e is preserved. Unknown units are flagged rather than silently dropped.
"""
from __future__ import annotations

from typing import Optional

# raw_unit -> (canonical_unit, multiplier_to_canonical)
UNIT_MAP = {
    "l": ("l", 1.0),
    "liter": ("l", 1.0),
    "litre": ("l", 1.0),
    "ml": ("l", 0.001),
    "kg": ("kg", 1.0),
    "g": ("kg", 0.001),
    "ton": ("kg", 907.18474),
    "tonne": ("kg", 1000.0),
    "t": ("kg", 1000.0),
    "kwh": ("kwh", 1.0),
    "mwh": ("kwh", 1000.0),
    "wh": ("kwh", 0.001),
    "mj": ("mj", 1.0),
    "gj": ("mj", 1000.0),
    "km": ("km", 1.0),
    "m": ("km", 0.001),
    "mile": ("km", 1.60934),
    "miles": ("km", 1.60934),
    "tonne_km": ("tonne_km", 1.0),
    "tkm": ("tonne_km", 1.0),
}


def convert_unit(amount: float, unit: str, emission_factor: Optional[float] = None) -> dict:
    """Convert a single amount/unit pair to canonical units.

    Returns ``{amount, unit, emission_factor, converted, known}``. When the unit
    is unknown the values are returned unchanged with ``known=False``.
    """
    raw_unit = str(unit).strip().lower()
    mapping = UNIT_MAP.get(raw_unit)

    if mapping is None:
        return {
            "amount": amount,
            "unit": unit,
            "emission_factor": emission_factor,
            "converted": False,
            "known": False,
            "warning": f"Unknown unit '{unit}'; kept as-is.",
        }

    canonical_unit, multiplier = mapping
    new_amount = float(amount) * multiplier if amount is not None else amount
    new_ef = (float(emission_factor) / multiplier) if emission_factor is not None else None

    return {
        "amount": new_amount,
        "unit": canonical_unit,
        "emission_factor": new_ef,
        "converted": raw_unit != canonical_unit,
        "known": True,
        "warning": None,
    }


def normalize_stages(stages: list[dict]) -> tuple[list[dict], list[str]]:
    """Normalize every stage's amount/unit/EF, collecting conversion warnings."""
    out: list[dict] = []
    warnings: list[str] = []
    converted: list[str] = []

    for stage in stages:
        result = convert_unit(
            stage.get("amount"), stage.get("unit", ""), stage.get("emission_factor")
        )
        new_stage = dict(stage)
        if result["known"]:
            new_stage["amount"] = result["amount"]
            new_stage["unit"] = result["unit"]
            if result["emission_factor"] is not None:
                new_stage["emission_factor"] = result["emission_factor"]
            if result["converted"]:
                converted.append(f"{str(stage.get('unit')).lower()}->{result['unit']}")
        else:
            warnings.append(result["warning"])
        out.append(new_stage)

    if converted:
        warnings.append(f"Converted units: {', '.join(sorted(set(converted)))}")

    return out, warnings

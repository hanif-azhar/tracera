from __future__ import annotations

import pytest

from backend.services.lca_engine import sensitivity_analysis


def _stages():
    return [
        {"stage_name": "A1_raw_materials", "material_name": "Big", "amount": 100,
         "unit": "kg", "emission_factor": 2.0, "allocation_factor": 1.0},
        {"stage_name": "A3_manufacturing", "material_name": "Small", "amount": 1,
         "unit": "kg", "emission_factor": 1.0, "allocation_factor": 1.0},
    ]


def test_sensitivity_range():
    result = sensitivity_analysis(_stages(), variation_pct=0.10)
    assert result["variation_pct"] == 0.10
    assert result["base_co2e"] == pytest.approx(201.0)
    for s in result["sensitivities"]:
        assert s["high_co2e"] >= s["base_co2e"] >= s["low_co2e"]


def test_sensitivity_ranking():
    result = sensitivity_analysis(_stages(), variation_pct=0.10)
    pcts = [s["sensitivity_pct"] for s in result["sensitivities"]]
    # Sorted descending — the largest-contributing stage is most sensitive.
    assert pcts == sorted(pcts, reverse=True)
    assert result["sensitivities"][0]["material"] == "Big"


def test_sensitivity_zero_variation():
    result = sensitivity_analysis(_stages(), variation_pct=0.0)
    for s in result["sensitivities"]:
        assert s["high_co2e"] == pytest.approx(s["low_co2e"])

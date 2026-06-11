from __future__ import annotations

import pytest

from backend.services.lca_engine import calculate_scenario


def _stages():
    return [
        {"stage_name": "A1_raw_materials", "material_name": "Clinker", "amount": 100,
         "unit": "kg", "emission_factor": 1.0, "allocation_factor": 1.0},
        {"stage_name": "A3_manufacturing", "material_name": "Coal", "amount": 50,
         "unit": "kg", "emission_factor": 2.0, "allocation_factor": 1.0},
    ]


def test_scenario_reduction():
    # Base = 100 + 100 = 200. Halve A3's factor -> 100 + 50 = 150.
    result = calculate_scenario(_stages(), reductions={"A3_manufacturing": 50})
    assert result["base_co2e_kgco2e"] == pytest.approx(200.0)
    assert result["scenario_co2e_kgco2e"] == pytest.approx(150.0)
    assert result["reduction_kgco2e"] == pytest.approx(50.0)
    assert result["reduction_pct"] == pytest.approx(25.0)


def test_target_met():
    result = calculate_scenario(
        _stages(), reductions={"A1_raw_materials": 50, "A3_manufacturing": 50}, target_co2e=160
    )
    assert result["target_met"] is True


def test_target_not_met():
    result = calculate_scenario(_stages(), reductions={"A3_manufacturing": 10}, target_co2e=100)
    assert result["target_met"] is False


def test_scenario_no_reductions_unchanged():
    result = calculate_scenario(_stages(), reductions={})
    assert result["scenario_co2e_kgco2e"] == pytest.approx(result["base_co2e_kgco2e"])


def test_scenario_target_none():
    result = calculate_scenario(_stages(), reductions={"A3_manufacturing": 20})
    assert result["target_met"] is None

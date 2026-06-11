from __future__ import annotations

import pytest

from backend.services.lca_engine import build_sankey, calculate_lca


def _simple():
    return [
        {"stage_name": "A1_raw_materials", "material_name": "Steel", "amount": 10,
         "unit": "kg", "emission_factor": 2.0, "allocation_factor": 1.0},
        {"stage_name": "A3_manufacturing", "material_name": "Energy", "amount": 5,
         "unit": "kWh", "emission_factor": 1.0, "allocation_factor": 1.0},
    ]


def test_basic_lca_calculation():
    result = calculate_lca(_simple())
    # 10*2 + 5*1 = 25
    assert result["total_co2e_kgco2e"] == pytest.approx(25.0)
    assert len(result["stage_breakdown"]) == 2


def test_cradle_to_gate_boundary(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_gate")
    stages = {r["stage"] for r in result["stage_breakdown"]}
    assert all(s.startswith(("A1", "A2", "A3")) for s in stages)
    assert not any(s.startswith(("A4", "B_", "C_")) for s in stages)


def test_cradle_to_grave_boundary(sample_stages):
    gate = calculate_lca(sample_stages, system_boundary="cradle_to_gate")["total_co2e_kgco2e"]
    grave = calculate_lca(sample_stages, system_boundary="cradle_to_grave")["total_co2e_kgco2e"]
    # Grave includes A4 + C which add emissions on top of the gate boundary.
    assert grave > gate


def test_gate_to_gate_boundary(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="gate_to_gate")
    stages = {r["stage"] for r in result["stage_breakdown"]}
    assert all(s.startswith("A3") for s in stages)


def test_allocation_factor_applied():
    stages = [
        {"stage_name": "A1_raw_materials", "material_name": "X", "amount": 100,
         "unit": "kg", "emission_factor": 1.0, "allocation_factor": 0.5},
    ]
    result = calculate_lca(stages)
    assert result["total_co2e_kgco2e"] == pytest.approx(50.0)


def test_hotspot_identification(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_gate")
    # A3 manufacturing (coal) dominates.
    assert result["hotspot_stage"].startswith("A3")
    assert result["hotspot_pct"] > 50


def test_co2e_per_functional_unit():
    result = calculate_lca(_simple(), functional_unit=5.0)
    assert result["co2e_per_functional_unit"] == pytest.approx(5.0)  # 25 / 5


def test_pct_of_total_sums_to_100():
    result = calculate_lca(_simple())
    total_pct = sum(r["pct_of_total"] for r in result["stage_breakdown"])
    assert total_pct == pytest.approx(100.0)


def test_empty_stages_safe():
    result = calculate_lca([])
    assert result["total_co2e_kgco2e"] == 0
    assert result["hotspot_stage"] is None


def test_energy_and_water_aggregated():
    stages = [
        {"stage_name": "A3_manufacturing", "material_name": "X", "amount": 1,
         "unit": "kg", "emission_factor": 1.0, "allocation_factor": 1.0,
         "energy_mj": 12.0, "water_liters": 30.0},
    ]
    result = calculate_lca(stages)
    assert result["total_energy_mj"] == pytest.approx(12.0)
    assert result["total_water_liters"] == pytest.approx(30.0)


def test_build_sankey_structure(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_gate")
    sankey = build_sankey(result["stage_breakdown"])
    assert "nodes" in sankey and "links" in sankey
    assert len(sankey["nodes"]) > 0
    assert all({"source", "target", "value"} <= set(link) for link in sankey["links"])

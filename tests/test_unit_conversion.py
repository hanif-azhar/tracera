from __future__ import annotations

import pytest

from backend.services.unit_converter import convert_unit, normalize_stages


def test_mass_conversion():
    # 1000 g -> 1 kg, EF scales inversely so CO2e is preserved.
    result = convert_unit(1000.0, "g", emission_factor=0.5)
    assert result["unit"] == "kg"
    assert result["amount"] == pytest.approx(1.0)
    assert result["emission_factor"] == pytest.approx(500.0)
    assert result["converted"] is True


def test_tonne_conversion():
    result = convert_unit(2.0, "tonne", emission_factor=1.0)
    assert result["unit"] == "kg"
    assert result["amount"] == pytest.approx(2000.0)


def test_energy_conversion():
    # 1 MWh -> 1000 kWh
    result = convert_unit(1.0, "MWh", emission_factor=0.85)
    assert result["unit"] == "kwh"
    assert result["amount"] == pytest.approx(1000.0)
    assert result["emission_factor"] == pytest.approx(0.00085)


def test_distance_conversion():
    # 1 mile -> 1.60934 km
    result = convert_unit(1.0, "mile", emission_factor=0.1)
    assert result["unit"] == "km"
    assert result["amount"] == pytest.approx(1.60934)


def test_unknown_unit_flagged():
    result = convert_unit(10.0, "bbl", emission_factor=2.0)
    assert result["known"] is False
    assert result["unit"] == "bbl"  # kept as-is
    assert result["warning"] is not None


def test_co2e_preserved_after_conversion():
    result = convert_unit(1000.0, "g", emission_factor=0.5)
    assert result["amount"] * result["emission_factor"] == pytest.approx(1000.0 * 0.5)


def test_normalize_stages_collects_warnings():
    stages = [
        {"stage_name": "A1", "amount": 1000, "unit": "g", "emission_factor": 0.5},
        {"stage_name": "A2", "amount": 10, "unit": "bbl", "emission_factor": 2.0},
    ]
    converted, warnings = normalize_stages(stages)
    assert converted[0]["unit"] == "kg"
    assert any("Unknown unit" in w for w in warnings)
    assert any("Converted units" in w for w in warnings)

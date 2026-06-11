from __future__ import annotations

import pytest

from backend.services.cbam_calculator import (
    calculate_cbam,
    cost_projection,
    load_benchmarks,
)


def test_cbam_above_benchmark():
    # 1000 kgCO2e/t vs cement benchmark 766 -> liability charged on excess.
    result = calculate_cbam(1000.0, export_volume_tonnes=1000, product_category="cement")
    assert result["cbam_exempt"] is False
    assert result["excess_above_benchmark_tco2e"] > 0
    assert result["cbam_liability_eur"] > 0


def test_cbam_below_benchmark_exempt():
    # 500 kgCO2e/t is below the cement benchmark (766) -> exempt.
    result = calculate_cbam(500.0, export_volume_tonnes=1000, product_category="cement")
    assert result["cbam_exempt"] is True
    assert result["cbam_liability_eur"] == 0
    assert result["cbam_liability_idr"] == 0


def test_cbam_cement_defaults():
    result = calculate_cbam(800.0, export_volume_tonnes=100, product_category="cement")
    assert result["eu_benchmark_kgco2e_per_t"] == pytest.approx(766.0)


def test_cbam_liability_calculation():
    # embedded 1000, benchmark 766, volume 1000 t, price 55 EUR
    # excess = (1000-766)*1000/1000 = 234 tCO2e ; liability = 234*55
    result = calculate_cbam(
        1000.0, export_volume_tonnes=1000, eu_carbon_price_eur=55.0, product_category="cement"
    )
    assert result["excess_above_benchmark_tco2e"] == pytest.approx(234.0)
    assert result["cbam_liability_eur"] == pytest.approx(234.0 * 55.0)


def test_cbam_eur_to_idr_conversion():
    result = calculate_cbam(
        1000.0, export_volume_tonnes=1000, eu_carbon_price_eur=55.0,
        product_category="cement", eur_to_idr=18000.0,
    )
    assert result["cbam_liability_idr"] == pytest.approx(result["cbam_liability_eur"] * 18000.0)


def test_cbam_custom_benchmark_override():
    result = calculate_cbam(
        1000.0, export_volume_tonnes=10, eu_benchmark_kgco2e_per_tonne=500.0,
        product_category="cement",
    )
    assert result["eu_benchmark_kgco2e_per_t"] == pytest.approx(500.0)


def test_cbam_intensity_vs_benchmark():
    result = calculate_cbam(766.0 * 2, export_volume_tonnes=10, product_category="cement")
    assert result["intensity_vs_benchmark_pct"] == pytest.approx(100.0)


def test_load_benchmarks_has_sectors():
    benchmarks = load_benchmarks()
    for sector in ("cement", "steel", "aluminium", "fertilizer"):
        assert sector in benchmarks


def test_cost_projection_shape():
    proj = cost_projection(1000.0, export_volume_tonnes=1000, product_category="cement", years=5)
    assert proj["years"] == 5
    for label, points in proj["scenarios"].items():
        assert len(points) == 5
        assert points[0]["year"] == 2026

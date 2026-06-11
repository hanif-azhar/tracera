from __future__ import annotations

import pytest

from backend.services.epd_generator import export_epd_pdf, generate_epd
from backend.services.lca_engine import calculate_lca


def _product():
    return {
        "name": "Test Cement", "manufacturer": "PT Demo", "category": "cement",
        "functional_unit": "1 tonne", "functional_unit_amount": 1.0,
        "system_boundary": "cradle_to_grave", "reference_year": 2024,
    }


def _epd(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_grave")
    return generate_epd(
        product=_product(),
        stage_breakdown=result["stage_breakdown"],
        total_gwp=result["co2e_per_functional_unit"],
        data_quality={"grade": "A", "score": 100},
    )


def test_epd_structure(sample_stages):
    epd = _epd(sample_stages)
    assert epd["product"]["name"] == "Test Cement"
    assert "EN 15804" in epd["standard"]
    modules = {m["module"] for m in epd["modules"]}
    assert {"A1-A3", "A4", "B", "C"} == modules
    assert epd["verified"] is False


def test_epd_stage_totals(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_grave")
    epd = _epd(sample_stages)
    module_sum = sum(m["gwp_kgco2e"] for m in epd["modules"])
    assert module_sum == pytest.approx(result["co2e_per_functional_unit"], rel=1e-6)


def test_epd_a1_a3_grouping(sample_stages):
    epd = _epd(sample_stages)
    a13 = next(m for m in epd["modules"] if m["module"] == "A1-A3")
    # A1+A2+A3 collapse into the product stage and should dominate for cement.
    assert a13["gwp_kgco2e"] > 0


def test_epd_pdf_magic_bytes(sample_stages):
    epd = _epd(sample_stages)
    pdf = export_epd_pdf(epd)
    assert pdf.getvalue()[:4] == b"%PDF"


def test_epd_verified_flag(sample_stages):
    result = calculate_lca(sample_stages, system_boundary="cradle_to_grave")
    epd = generate_epd(
        product=_product(), stage_breakdown=result["stage_breakdown"],
        total_gwp=result["co2e_per_functional_unit"],
        data_quality={"grade": "A", "score": 100}, verified=True,
    )
    assert epd["verified"] is True
    assert "verified" in epd["verification_note"].lower()

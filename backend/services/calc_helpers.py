"""Shared helpers tying the ORM models to the pure calculation services."""
from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from backend import models
from backend.services import data_quality, lca_engine
from backend.services.cbam_calculator import load_benchmarks

# Industry benchmark intensities (kgCO2e per functional unit) for "your product
# vs industry average" comparison on the LCA results panel.
INDUSTRY_BENCHMARKS = {
    "cement": {"co2e": 840.0, "source": "GNR/WBCSD global cement average 2022"},
    "steel": {"co2e": 1850.0, "source": "worldsteel global average 2022"},
    "palm_oil": {"co2e": 1100.0, "source": "RSPO sector average 2022"},
    "textile": {"co2e": 8000.0, "source": "Ecoinvent / Higg MSI 2023"},
    "aluminium": {"co2e": 8600.0, "source": "IAI global average 2022"},
    "fertilizer": {"co2e": 1700.0, "source": "Fertilizers Europe 2022"},
}


def stage_to_dict(stage: models.LCAStage) -> dict:
    return {
        "stage_name": stage.stage_name,
        "material_name": stage.material_name,
        "amount": stage.amount,
        "unit": stage.unit,
        "emission_factor": stage.emission_factor,
        "ef_source": stage.ef_source,
        "allocation_factor": stage.allocation_factor,
        "energy_mj": stage.energy_mj,
        "water_liters": stage.water_liters,
        "data_type": stage.data_type,
    }


def stages_for_product(db: Session, product_id: UUID) -> list[dict]:
    rows = (
        db.query(models.LCAStage)
        .filter(models.LCAStage.product_id == product_id)
        .order_by(models.LCAStage.stage_name)
        .all()
    )
    return [stage_to_dict(s) for s in rows]


def benchmark_for(category: str | None) -> dict | None:
    if not category:
        return None
    return INDUSTRY_BENCHMARKS.get(category)


def compute_result(product: models.Product, stages: list[dict]) -> dict:
    """Run the full LCA + data-quality assessment for a product's stages."""
    result = lca_engine.calculate_lca(
        stages,
        functional_unit=product.functional_unit_amount or 1.0,
        system_boundary=product.system_boundary or "cradle_to_gate",
    )
    dq = data_quality.score_data_quality(stages)
    bench = benchmark_for(product.category)

    result["data_quality_score"] = dq["score"]
    result["data_quality_grade"] = dq["grade"]
    result["data_quality_issues"] = dq["issues"]
    result["benchmark_co2e"] = bench["co2e"] if bench else None
    result["benchmark_source"] = bench["source"] if bench else None
    result["sankey"] = lca_engine.build_sankey(result["stage_breakdown"])
    return result


def store_result(db: Session, product: models.Product, result: dict) -> models.LCAResult:
    """Persist a calculation run as an LCAResult row."""
    row = models.LCAResult(
        product_id=product.id,
        total_co2e_kgco2e=result["co2e_per_functional_unit"],
        total_energy_mj=result["total_energy_mj"],
        total_water_liters=result["total_water_liters"],
        hotspot_stage=result["hotspot_stage"],
        hotspot_pct=result["hotspot_pct"],
        benchmark_co2e=result.get("benchmark_co2e"),
        benchmark_source=result.get("benchmark_source"),
        data_quality_score=result.get("data_quality_score"),
        data_quality_grade=result.get("data_quality_grade"),
        inputs_json=result.get("stage_breakdown"),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

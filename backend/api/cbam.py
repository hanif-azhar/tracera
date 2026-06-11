"""CBAM exposure endpoints — NEW (GUIDELINES §5.3, §6 CBAM)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import get_db
from backend.services import calc_helpers, cbam_calculator

router = APIRouter(prefix="/api", tags=["cbam"])


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _embedded_carbon(db: Session, product: models.Product) -> float:
    """Embedded carbon per functional unit from the latest result, else live calc."""
    row = (
        db.query(models.LCAResult)
        .filter(models.LCAResult.product_id == product.id)
        .order_by(models.LCAResult.calculated_at.desc())
        .first()
    )
    if row and row.total_co2e_kgco2e is not None:
        return row.total_co2e_kgco2e
    stages = calc_helpers.stages_for_product(db, product.id)
    result = calc_helpers.compute_result(product, stages)
    return result["co2e_per_functional_unit"]


@router.post("/products/{product_id}/cbam")
def assess_cbam(product_id: UUID, payload: schemas.CBAMInput, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    embedded = _embedded_carbon(db, product)
    category = payload.product_category or product.category or "cement"

    result = cbam_calculator.calculate_cbam(
        embedded_carbon_kgco2e_per_tonne=embedded,
        export_volume_tonnes=payload.export_volume_tonnes,
        eu_carbon_price_eur=payload.eu_carbon_price_eur,
        eu_benchmark_kgco2e_per_tonne=payload.eu_benchmark_kgco2e_per_tonne,
        product_category=category,
        eur_to_idr=payload.eur_to_idr,
    )
    projection = cbam_calculator.cost_projection(
        embedded_carbon_kgco2e_per_tonne=embedded,
        export_volume_tonnes=payload.export_volume_tonnes,
        product_category=category,
        eu_benchmark_kgco2e_per_tonne=payload.eu_benchmark_kgco2e_per_tonne,
        eur_to_idr=payload.eur_to_idr,
    )

    assessment = models.CBAMAssessment(
        product_id=product.id,
        export_volume_tonnes=payload.export_volume_tonnes,
        embedded_carbon_kgco2e=embedded,
        eu_carbon_price_eur=payload.eu_carbon_price_eur,
        eu_benchmark_kgco2e=result["eu_benchmark_kgco2e_per_t"],
        cbam_liability_eur=result["cbam_liability_eur"],
        cbam_liability_idr=result["cbam_liability_idr"],
        assessment_year=payload.assessment_year,
        notes=payload.notes,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    return {
        "assessment_id": str(assessment.id),
        **result,
        "projection": projection,
        "exempt_target": cbam_calculator.footprint_for_exempt(
            payload.export_volume_tonnes, category, payload.eu_benchmark_kgco2e_per_tonne
        ),
    }


@router.get("/products/{product_id}/cbam", response_model=list[schemas.CBAMOut])
def list_cbam(product_id: UUID, db: Session = Depends(get_db)):
    _get_product(db, product_id)
    return (
        db.query(models.CBAMAssessment)
        .filter(models.CBAMAssessment.product_id == product_id)
        .order_by(models.CBAMAssessment.created_at.desc())
        .all()
    )


@router.get("/cbam/benchmarks")
def benchmarks():
    """List EU CBAM sector benchmarks."""
    return cbam_calculator.load_benchmarks()

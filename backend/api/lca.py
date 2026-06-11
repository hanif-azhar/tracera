"""LCA calculation endpoints — calculate, sensitivity, latest result."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import get_db
from backend.services import calc_helpers, lca_engine

router = APIRouter(prefix="/api", tags=["lca"])


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/products/{product_id}/calculate")
def calculate(product_id: UUID, db: Session = Depends(get_db)):
    """Run the LCA calculation and persist it as the latest result."""
    product = _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages to calculate.")

    result = calc_helpers.compute_result(product, stages)
    calc_helpers.store_result(db, product, result)
    return result


@router.post("/products/{product_id}/sensitivity")
def sensitivity(
    product_id: UUID, payload: schemas.SensitivityInput, db: Session = Depends(get_db)
):
    product = _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages.")
    return lca_engine.sensitivity_analysis(
        stages,
        variation_pct=payload.variation_pct,
        functional_unit=product.functional_unit_amount or 1.0,
        system_boundary=product.system_boundary or "cradle_to_gate",
    )


@router.get("/products/{product_id}/results", response_model=schemas.LCAResultOut)
def latest_result(product_id: UUID, db: Session = Depends(get_db)):
    _get_product(db, product_id)
    row = (
        db.query(models.LCAResult)
        .filter(models.LCAResult.product_id == product_id)
        .order_by(models.LCAResult.calculated_at.desc())
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail="No saved result. Run a calculation first.")
    return row

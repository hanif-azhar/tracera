"""Scenario + target planner endpoints (GUIDELINES §5.4, §6 Scenarios)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import get_db
from backend.services import calc_helpers, lca_engine

router = APIRouter(prefix="/api", tags=["scenarios"])


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _run(db: Session, product: models.Product, payload: schemas.ScenarioInput) -> dict:
    stages = calc_helpers.stages_for_product(db, product.id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages.")
    return lca_engine.calculate_scenario(
        base_stages=stages,
        reductions=payload.reductions,
        target_co2e=payload.target_co2e,
        functional_unit=product.functional_unit_amount or 1.0,
        system_boundary=product.system_boundary or "cradle_to_gate",
    )


@router.post("/products/{product_id}/scenarios")
def create_scenario(product_id: UUID, payload: schemas.ScenarioInput, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    result = _run(db, product, payload)
    return {"name": payload.name or "Scenario", **result}


@router.get("/products/{product_id}/scenarios")
def list_scenarios(product_id: UUID, db: Session = Depends(get_db)):
    # Scenarios are computed on demand in the MVP; this returns the available
    # stage names that can be targeted for reductions.
    _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    stage_names = sorted({s["stage_name"] for s in stages})
    return {"stages": stage_names}


@router.post("/products/{product_id}/scenarios/compare")
def compare_scenarios(
    product_id: UUID, payloads: list[schemas.ScenarioInput], db: Session = Depends(get_db)
):
    product = _get_product(db, product_id)
    return {"scenarios": [{"name": p.name or f"Scenario {i+1}", **_run(db, product, p)}
                          for i, p in enumerate(payloads)]}

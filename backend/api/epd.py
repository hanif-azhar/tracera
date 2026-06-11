"""EPD generation endpoints — NEW (GUIDELINES §5, §6 EPD)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend import models
from backend.database import get_db
from backend.services import calc_helpers, epd_generator

router = APIRouter(prefix="/api", tags=["epd"])


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _build_epd(db: Session, product: models.Product, verified: bool = False) -> dict:
    stages = calc_helpers.stages_for_product(db, product.id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages.")
    result = calc_helpers.compute_result(product, stages)
    product_dict = {
        "name": product.name,
        "manufacturer": product.company.name if product.company else "",
        "category": product.category,
        "functional_unit": product.functional_unit,
        "functional_unit_amount": product.functional_unit_amount,
        "system_boundary": product.system_boundary,
        "reference_year": product.reference_year,
    }
    return epd_generator.generate_epd(
        product=product_dict,
        stage_breakdown=result["stage_breakdown"],
        total_gwp=result["co2e_per_functional_unit"],
        data_quality={
            "grade": result["data_quality_grade"],
            "score": result["data_quality_score"],
        },
        manufacturer=product_dict["manufacturer"],
        verified=verified,
    )


@router.post("/products/{product_id}/epd")
def generate(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    return _build_epd(db, product)


@router.get("/products/{product_id}/epd")
def get_epd(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    return _build_epd(db, product)


@router.post("/products/{product_id}/epd/export")
def export_epd(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    epd = _build_epd(db, product)
    pdf = epd_generator.export_epd_pdf(epd)
    filename = f"EPD_{product.name.replace(' ', '_')}.pdf"
    return Response(
        content=pdf.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

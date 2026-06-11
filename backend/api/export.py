"""Export endpoints — PDF / Excel / JSON (GUIDELINES §6 Export)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend import models
from backend.database import get_db
from backend.services import calc_helpers, export_report

router = APIRouter(prefix="/api", tags=["export"])


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _product_dict(product: models.Product) -> dict:
    return {
        "name": product.name,
        "category": product.category,
        "functional_unit": product.functional_unit,
        "functional_unit_amount": product.functional_unit_amount,
        "system_boundary": product.system_boundary,
        "reference_year": product.reference_year,
    }


@router.post("/products/{product_id}/export/pdf")
def export_pdf(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages.")
    result = calc_helpers.compute_result(product, stages)
    pdf = export_report.export_lca_pdf(_product_dict(product), result)
    filename = f"LCA_{product.name.replace(' ', '_')}.pdf"
    return Response(
        content=pdf.getvalue(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/products/{product_id}/export/excel")
def export_excel(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    if not stages:
        raise HTTPException(status_code=400, detail="Product has no LCA stages.")
    result = calc_helpers.compute_result(product, stages)
    xlsx = export_report.export_lca_excel(_product_dict(product), result, stages)
    filename = f"LCA_{product.name.replace(' ', '_')}.xlsx"
    return Response(
        content=xlsx.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/products/{product_id}/export/json")
def export_json(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    stages = calc_helpers.stages_for_product(db, product_id)
    result = calc_helpers.compute_result(product, stages) if stages else None
    return {
        "product": _product_dict(product),
        "stages": stages,
        "result": result,
    }

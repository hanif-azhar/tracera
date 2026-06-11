"""Portfolio dashboard summary endpoint (GUIDELINES §6 Dashboard, §7)."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models
from backend.database import get_db
from backend.services import calc_helpers

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/{company_id}")
def dashboard(company_id: UUID, db: Session = Depends(get_db)):
    company = db.get(models.Company, company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")

    products = (
        db.query(models.Product)
        .filter(models.Product.company_id == company_id)
        .order_by(models.Product.created_at.desc())
        .all()
    )

    portfolio = []
    footprints = []
    dq_scores = []
    hotspot_counts: dict[str, int] = {}
    above_benchmark = 0
    cbam_total_eur = 0.0
    cbam_total_idr = 0.0

    for product in products:
        stages = calc_helpers.stages_for_product(db, product.id)
        result = calc_helpers.compute_result(product, stages) if stages else None
        footprint = result["co2e_per_functional_unit"] if result else 0.0
        grade = result["data_quality_grade"] if result else None
        bench = result.get("benchmark_co2e") if result else None

        if result:
            footprints.append(footprint)
            dq_scores.append(result["data_quality_score"])
            hs = result.get("hotspot_stage")
            if hs:
                hotspot_counts[hs] = hotspot_counts.get(hs, 0) + 1
            if bench and footprint > bench:
                above_benchmark += 1

        # Roll up the most recent CBAM assessment per product.
        latest_cbam = (
            db.query(models.CBAMAssessment)
            .filter(models.CBAMAssessment.product_id == product.id)
            .order_by(models.CBAMAssessment.created_at.desc())
            .first()
        )
        if latest_cbam:
            cbam_total_eur += latest_cbam.cbam_liability_eur or 0.0
            cbam_total_idr += latest_cbam.cbam_liability_idr or 0.0

        portfolio.append(
            {
                "id": str(product.id),
                "name": product.name,
                "category": product.category,
                "functional_unit": product.functional_unit,
                "system_boundary": product.system_boundary,
                "co2e_per_fu": footprint,
                "benchmark_co2e": bench,
                "data_quality_grade": grade,
                "cbam_liability_idr": latest_cbam.cbam_liability_idr if latest_cbam else None,
                "cbam_exempt": (
                    (latest_cbam.cbam_liability_eur or 0) == 0 if latest_cbam else None
                ),
            }
        )

    avg_footprint = sum(footprints) / len(footprints) if footprints else 0.0
    avg_dq = sum(dq_scores) / len(dq_scores) if dq_scores else 0.0

    return {
        "company": {"id": str(company.id), "name": company.name, "industry": company.industry},
        "total_products": len(products),
        "avg_footprint_kgco2e": avg_footprint,
        "total_cbam_eur": cbam_total_eur,
        "total_cbam_idr": cbam_total_idr,
        "products_above_benchmark": above_benchmark,
        "avg_data_quality_score": avg_dq,
        "hotspot_distribution": [
            {"stage": k, "count": v} for k, v in sorted(hotspot_counts.items())
        ],
        "portfolio": portfolio,
    }

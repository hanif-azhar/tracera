"""Company, Product and LCA Stage CRUD endpoints."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import get_db

router = APIRouter(prefix="/api", tags=["products"])


def _get_company(db: Session, company_id: UUID) -> models.Company:
    company = db.get(models.Company, company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return company


def _get_product(db: Session, product_id: UUID) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


def _get_stage(db: Session, stage_id: UUID) -> models.LCAStage:
    stage = db.get(models.LCAStage, stage_id)
    if stage is None:
        raise HTTPException(status_code=404, detail="Stage not found")
    return stage


def _recompute_stage_co2e(stage: models.LCAStage) -> None:
    allocation = stage.allocation_factor if stage.allocation_factor is not None else 1.0
    stage.co2e_kgco2e = (stage.amount or 0) * (stage.emission_factor or 0) * allocation


# ---------------------------------------------------------------------------
# Companies
# ---------------------------------------------------------------------------
@router.post("/companies", response_model=schemas.CompanyOut, status_code=201)
def create_company(payload: schemas.CompanyCreate, db: Session = Depends(get_db)):
    company = models.Company(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@router.get("/companies", response_model=list[schemas.CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    return db.query(models.Company).order_by(models.Company.created_at.desc()).all()


@router.get("/companies/{company_id}", response_model=schemas.CompanyOut)
def get_company(company_id: UUID, db: Session = Depends(get_db)):
    return _get_company(db, company_id)


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------
@router.post("/companies/{company_id}/products", response_model=schemas.ProductOut, status_code=201)
def create_product(company_id: UUID, payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    _get_company(db, company_id)
    product = models.Product(company_id=company_id, **payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/companies/{company_id}/products", response_model=list[schemas.ProductOut])
def list_products(company_id: UUID, db: Session = Depends(get_db)):
    _get_company(db, company_id)
    return (
        db.query(models.Product)
        .filter(models.Product.company_id == company_id)
        .order_by(models.Product.created_at.desc())
        .all()
    )


@router.get("/products/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: UUID, db: Session = Depends(get_db)):
    return _get_product(db, product_id)


@router.put("/products/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: UUID, payload: schemas.ProductUpdate, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: UUID, db: Session = Depends(get_db)):
    product = _get_product(db, product_id)
    db.delete(product)
    db.commit()
    return None


# ---------------------------------------------------------------------------
# LCA Stages
# ---------------------------------------------------------------------------
@router.post("/products/{product_id}/stages", response_model=schemas.StageOut, status_code=201)
def add_stage(product_id: UUID, payload: schemas.StageCreate, db: Session = Depends(get_db)):
    _get_product(db, product_id)
    stage = models.LCAStage(product_id=product_id, **payload.model_dump())
    _recompute_stage_co2e(stage)
    db.add(stage)
    db.commit()
    db.refresh(stage)
    return stage


@router.get("/products/{product_id}/stages", response_model=list[schemas.StageOut])
def list_stages(product_id: UUID, db: Session = Depends(get_db)):
    _get_product(db, product_id)
    return (
        db.query(models.LCAStage)
        .filter(models.LCAStage.product_id == product_id)
        .order_by(models.LCAStage.stage_name)
        .all()
    )


@router.put("/stages/{stage_id}", response_model=schemas.StageOut)
def update_stage(stage_id: UUID, payload: schemas.StageUpdate, db: Session = Depends(get_db)):
    stage = _get_stage(db, stage_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(stage, field, value)
    _recompute_stage_co2e(stage)
    db.commit()
    db.refresh(stage)
    return stage


@router.delete("/stages/{stage_id}", status_code=204)
def delete_stage(stage_id: UUID, db: Session = Depends(get_db)):
    stage = _get_stage(db, stage_id)
    db.delete(stage)
    db.commit()
    return None

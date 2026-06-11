"""LCA factor library CRUD + search (GUIDELINES §6 Factor Library)."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.database import get_db

router = APIRouter(prefix="/api/factors", tags=["factors"])


def _get_factor(db: Session, factor_id: UUID) -> models.LCAFactor:
    factor = db.get(models.LCAFactor, factor_id)
    if factor is None:
        raise HTTPException(status_code=404, detail="Factor not found")
    return factor


@router.get("", response_model=list[schemas.FactorOut])
def list_factors(db: Session = Depends(get_db)):
    return db.query(models.LCAFactor).order_by(models.LCAFactor.name).all()


@router.post("", response_model=schemas.FactorOut, status_code=201)
def create_factor(payload: schemas.FactorCreate, db: Session = Depends(get_db)):
    factor = models.LCAFactor(**payload.model_dump())
    db.add(factor)
    db.commit()
    db.refresh(factor)
    return factor


@router.get("/search", response_model=list[schemas.FactorOut])
def search_factors(
    category: Optional[str] = None,
    stage: Optional[str] = None,
    region: Optional[str] = None,
    year: Optional[int] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.LCAFactor)
    if category:
        query = query.filter(models.LCAFactor.category == category)
    if stage:
        query = query.filter(models.LCAFactor.stage == stage)
    if region:
        query = query.filter(models.LCAFactor.region == region)
    if year:
        query = query.filter(models.LCAFactor.year == year)
    if q:
        query = query.filter(models.LCAFactor.name.ilike(f"%{q}%"))
    return query.order_by(models.LCAFactor.name).all()


@router.put("/{factor_id}", response_model=schemas.FactorOut)
def update_factor(factor_id: UUID, payload: schemas.FactorUpdate, db: Session = Depends(get_db)):
    factor = _get_factor(db, factor_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(factor, field, value)
    db.commit()
    db.refresh(factor)
    return factor


@router.delete("/{factor_id}", status_code=204)
def delete_factor(factor_id: UUID, db: Session = Depends(get_db)):
    factor = _get_factor(db, factor_id)
    db.delete(factor)
    db.commit()
    return None

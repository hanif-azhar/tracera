"""Pydantic v2 schemas — request/response models."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Company
# ---------------------------------------------------------------------------
class CompanyCreate(BaseModel):
    name: str
    industry: Optional[str] = None
    country: str = "Indonesia"


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    industry: Optional[str] = None
    country: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Product
# ---------------------------------------------------------------------------
class ProductCreate(BaseModel):
    name: str
    category: Optional[str] = None
    functional_unit: Optional[str] = None
    functional_unit_amount: float = 1.0
    system_boundary: str = "cradle_to_gate"
    reference_year: Optional[int] = None
    description: Optional[str] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    functional_unit: Optional[str] = None
    functional_unit_amount: Optional[float] = None
    system_boundary: Optional[str] = None
    reference_year: Optional[int] = None
    description: Optional[str] = None


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    company_id: UUID
    name: str
    category: Optional[str] = None
    functional_unit: Optional[str] = None
    functional_unit_amount: float
    system_boundary: str
    reference_year: Optional[int] = None
    description: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# LCA stage
# ---------------------------------------------------------------------------
class StageCreate(BaseModel):
    stage_name: str
    material_name: Optional[str] = None
    amount: float
    unit: str
    emission_factor: float
    ef_unit: Optional[str] = None
    ef_source: Optional[str] = None
    allocation_factor: float = 1.0
    energy_mj: Optional[float] = None
    water_liters: Optional[float] = None
    data_type: str = "measured"
    notes: Optional[str] = None


class StageUpdate(BaseModel):
    stage_name: Optional[str] = None
    material_name: Optional[str] = None
    amount: Optional[float] = None
    unit: Optional[str] = None
    emission_factor: Optional[float] = None
    ef_unit: Optional[str] = None
    ef_source: Optional[str] = None
    allocation_factor: Optional[float] = None
    energy_mj: Optional[float] = None
    water_liters: Optional[float] = None
    data_type: Optional[str] = None
    notes: Optional[str] = None


class StageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    product_id: UUID
    stage_name: str
    material_name: Optional[str] = None
    amount: float
    unit: str
    emission_factor: float
    ef_unit: Optional[str] = None
    ef_source: Optional[str] = None
    allocation_factor: float
    co2e_kgco2e: Optional[float] = None
    energy_mj: Optional[float] = None
    water_liters: Optional[float] = None
    data_type: Optional[str] = None
    notes: Optional[str] = None


# ---------------------------------------------------------------------------
# LCA result
# ---------------------------------------------------------------------------
class LCAResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    product_id: UUID
    total_co2e_kgco2e: Optional[float] = None
    total_energy_mj: Optional[float] = None
    total_water_liters: Optional[float] = None
    hotspot_stage: Optional[str] = None
    hotspot_pct: Optional[float] = None
    benchmark_co2e: Optional[float] = None
    benchmark_source: Optional[str] = None
    data_quality_score: Optional[float] = None
    data_quality_grade: Optional[str] = None
    inputs_json: Optional[Any] = None
    calculated_at: datetime


class SensitivityInput(BaseModel):
    variation_pct: float = 0.10


# ---------------------------------------------------------------------------
# CBAM
# ---------------------------------------------------------------------------
class CBAMInput(BaseModel):
    export_volume_tonnes: float
    eu_carbon_price_eur: float = 55.0
    eu_benchmark_kgco2e_per_tonne: Optional[float] = None
    product_category: Optional[str] = None
    eur_to_idr: float = 18000.0
    assessment_year: Optional[int] = None
    notes: Optional[str] = None


class CBAMOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    product_id: UUID
    export_volume_tonnes: float
    embedded_carbon_kgco2e: float
    eu_carbon_price_eur: float
    eu_benchmark_kgco2e: Optional[float] = None
    cbam_liability_eur: Optional[float] = None
    cbam_liability_idr: Optional[float] = None
    assessment_year: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------
class ScenarioInput(BaseModel):
    reductions: dict[str, float] = Field(default_factory=dict)
    target_co2e: Optional[float] = None
    name: Optional[str] = None


# ---------------------------------------------------------------------------
# Factor library
# ---------------------------------------------------------------------------
class FactorCreate(BaseModel):
    name: str
    category: Optional[str] = None
    stage: Optional[str] = None
    factor_value: float
    unit: Optional[str] = None
    region: Optional[str] = None
    year: Optional[int] = None
    source: Optional[str] = None
    notes: Optional[str] = None
    company_id: Optional[UUID] = None


class FactorUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    stage: Optional[str] = None
    factor_value: Optional[float] = None
    unit: Optional[str] = None
    region: Optional[str] = None
    year: Optional[int] = None
    source: Optional[str] = None
    notes: Optional[str] = None


class FactorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    company_id: Optional[UUID] = None
    name: str
    category: Optional[str] = None
    stage: Optional[str] = None
    factor_value: float
    unit: Optional[str] = None
    region: Optional[str] = None
    year: Optional[int] = None
    source: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

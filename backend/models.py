"""SQLAlchemy models — the 6 Tracera tables (GUIDELINES.md §4)."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.types import JSON

from backend.database import GUID, Base


class Company(Base):
    __tablename__ = "company"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    industry = Column(String)
    country = Column(String, default="Indonesia")
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("Product", back_populates="company", cascade="all, delete-orphan")
    factors = relationship("LCAFactor", back_populates="company", cascade="all, delete-orphan")


class Product(Base):
    """The core entity — one product = one LCA study."""

    __tablename__ = "product"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    company_id = Column(GUID, ForeignKey("company.id"), nullable=False)
    name = Column(String, nullable=False)               # "Semen Merah Putih OPC 43"
    category = Column(String)                            # cement, palm_oil, textile, etc
    functional_unit = Column(String)                     # "1 tonne of cement"
    functional_unit_amount = Column(Float, default=1.0)
    system_boundary = Column(String, default="cradle_to_gate")
    # cradle_to_gate / cradle_to_grave / gate_to_gate
    reference_year = Column(Integer)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="products")
    stages = relationship("LCAStage", back_populates="product", cascade="all, delete-orphan")
    results = relationship("LCAResult", back_populates="product", cascade="all, delete-orphan")
    cbam_assessments = relationship(
        "CBAMAssessment", back_populates="product", cascade="all, delete-orphan"
    )


class LCAStage(Base):
    """Individual lifecycle stages for a product."""

    __tablename__ = "lca_stage"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    product_id = Column(GUID, ForeignKey("product.id"), nullable=False)
    stage_name = Column(String, nullable=False)
    # A1_raw_materials / A2_transport / A3_manufacturing /
    # A4_transport_to_site / B_use / C_end_of_life
    material_name = Column(String)
    amount = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    emission_factor = Column(Float, nullable=False)      # kgCO2e per unit
    ef_unit = Column(String)                             # kgCO2e/tonne etc
    ef_source = Column(String)                           # Ecoinvent 3.9, DEFRA 2024 etc
    allocation_factor = Column(Float, default=1.0)       # 0-1 for co-product allocation
    co2e_kgco2e = Column(Float)                          # calculated: amount × ef × allocation
    energy_mj = Column(Float)                            # optional energy impact
    water_liters = Column(Float)                         # optional water impact
    data_type = Column(String, default="measured")       # measured / estimated
    notes = Column(Text)

    product = relationship("Product", back_populates="stages")


class LCAResult(Base):
    """Pre-calculated totals per product per run."""

    __tablename__ = "lca_result"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    product_id = Column(GUID, ForeignKey("product.id"), nullable=False)
    total_co2e_kgco2e = Column(Float)                    # total per functional unit
    total_energy_mj = Column(Float)
    total_water_liters = Column(Float)
    hotspot_stage = Column(String)                       # which stage dominates
    hotspot_pct = Column(Float)                          # % of total
    benchmark_co2e = Column(Float)                       # industry average for comparison
    benchmark_source = Column(String)
    data_quality_score = Column(Float)
    data_quality_grade = Column(String)
    inputs_json = Column(JSON)                           # full stage snapshot
    calculated_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="results")


class CBAMAssessment(Base):
    """EU Carbon Border Adjustment Mechanism exposure calculation."""

    __tablename__ = "cbam_assessment"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    product_id = Column(GUID, ForeignKey("product.id"), nullable=False)
    export_volume_tonnes = Column(Float, nullable=False)
    embedded_carbon_kgco2e = Column(Float, nullable=False)   # per tonne, from LCAResult
    eu_carbon_price_eur = Column(Float, default=55.0)        # current EU ETS price
    eu_benchmark_kgco2e = Column(Float)                      # EU sector benchmark
    cbam_liability_eur = Column(Float)                       # calculated
    cbam_liability_idr = Column(Float)                       # calculated
    assessment_year = Column(Integer)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="cbam_assessments")


class LCAFactor(Base):
    """User-managed LCA emission factor library."""

    __tablename__ = "lca_factor"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    company_id = Column(GUID, ForeignKey("company.id"), nullable=True)
    # NULL = global factor
    name = Column(String, nullable=False)
    category = Column(String)       # material, energy, transport, waste
    stage = Column(String)          # which LCA stage it applies to
    factor_value = Column(Float, nullable=False)
    unit = Column(String)           # kgCO2e/tonne, kgCO2e/kWh etc
    region = Column(String)         # Indonesia, SEA, Global
    year = Column(Integer)
    source = Column(String)         # Ecoinvent 3.9, DEFRA 2024 etc
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="factors")

"""First-run seeding: a default company, sample products, and global factors.

Sample products (cement + palm oil) let a user explore Tracera without entering
any data (GUIDELINES §11 note 5). Global LCA factors are loaded from
``data/lca_factors.json`` into the factor library.
"""
from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy.orm import Session

from backend import models

_DATA = Path(__file__).resolve().parents[1] / "data"


def _load_json(name: str):
    path = _DATA / name
    if not path.exists():
        return None
    return json.loads(path.read_text())


def seed_factors(db: Session) -> int:
    """Load global (company_id=NULL) factors from lca_factors.json once."""
    existing = db.query(models.LCAFactor).filter(models.LCAFactor.company_id.is_(None)).count()
    if existing:
        return 0

    data = _load_json("lca_factors.json") or {}
    category_for = {"materials": "material", "energy": "energy", "transport": "transport"}
    count = 0
    for group, items in data.items():
        category = category_for.get(group, group)
        for item in items:
            db.add(
                models.LCAFactor(
                    name=item["name"],
                    category=category,
                    factor_value=item["factor"],
                    unit=item.get("unit"),
                    region="Global",
                    year=item.get("year"),
                    source=item.get("source"),
                )
            )
            count += 1
    db.commit()
    return count


def seed_sample_products(db: Session) -> models.Company | None:
    """Create a demo company with the pre-loaded sample products, once."""
    if db.query(models.Company).count() > 0:
        return None

    company = models.Company(
        name="Demo Manufacturer", industry="cement", country="Indonesia"
    )
    db.add(company)
    db.flush()

    products = _load_json("sample_products.json") or []
    for p in products:
        product = models.Product(
            company_id=company.id,
            name=p["name"],
            category=p.get("category"),
            functional_unit=p.get("functional_unit"),
            functional_unit_amount=p.get("functional_unit_amount", 1.0),
            system_boundary=p.get("system_boundary", "cradle_to_gate"),
            reference_year=p.get("reference_year"),
            description=p.get("description"),
        )
        db.add(product)
        db.flush()
        for s in p.get("stages", []):
            amount = s["amount"]
            ef = s["emission_factor"]
            allocation = s.get("allocation_factor", 1.0)
            db.add(
                models.LCAStage(
                    product_id=product.id,
                    stage_name=s["stage_name"],
                    material_name=s.get("material_name"),
                    amount=amount,
                    unit=s["unit"],
                    emission_factor=ef,
                    ef_source=s.get("ef_source"),
                    allocation_factor=allocation,
                    co2e_kgco2e=amount * ef * allocation,
                )
            )

    db.commit()
    db.refresh(company)
    return company


def seed_all(db: Session) -> None:
    seed_factors(db)
    seed_sample_products(db)

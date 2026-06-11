"""Tracera FastAPI application entry point.

Product Carbon Footprint & LCA Platform — the "ASSESS" layer of the Lunavia
ESG Suite. Runs on port 8006 (GUIDELINES §11 note 9).
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import (
    cbam,
    dashboard,
    epd,
    export,
    factors,
    lca,
    products,
    scenarios,
)
from backend.database import SessionLocal, init_db
from backend.services import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Seed global factors + sample products on first run (GUIDELINES §11 note 5).
    db = SessionLocal()
    try:
        seed.seed_all(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Tracera API",
    description="Product Carbon Footprint & LCA Platform (Lunavia ESG Suite)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # MVP: single-user, no auth (GUIDELINES §11 note 10)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["meta"])
def health():
    return {"status": "ok", "product": "Tracera", "version": "1.0.0"}


for r in (products, lca, cbam, epd, scenarios, factors, export, dashboard):
    app.include_router(r.router)

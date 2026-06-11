# Tracera — Product Carbon Footprint & LCA Platform

The **ASSESS** layer of the Lunavia ESG Suite. Tracera measures the carbon
footprint embedded in each unit of a product across its full lifecycle —
critical for **EU CBAM** compliance, **EPD** generation, eco-labelling, and
supply-chain disclosure.

```
Emitly    → How much do we emit?          (MEASURE)
Compliya  → Are we compliant?             (COMPLY)
Tracera   → What's our product footprint? (ASSESS)  ← this product
Carvex    → Carbon strategy?              (STRATEGIZE)
```

Tracera is a full rebuild of two Streamlit prototypes onto the Lunavia stack:
the LCA engine, unit conversion, data-quality scoring and scenario planner are
migrated from **carbonsuitenew**; the product-phase / flow visualization
structure draws on **lca-visualizer**. New in Tracera: an **EU CBAM
calculator**, an **ISO 14025 / EN 15804 EPD generator**, and Indonesian supply
chain factors.

## Tech stack

```
Backend:   Python 3.11+ · FastAPI · SQLAlchemy · Pydantic v2
Database:  SQLite (local dev) · PostgreSQL (production)
Frontend:  React 18 · Vite · Tailwind · shadcn/ui · Recharts · D3 (Sankey)
Export:    reportlab (PDF) · openpyxl (Excel)
Ports:     8006 (backend) · 5176 (frontend dev)
```

## Running

### Backend

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8006
```

On first run the API seeds a demo company, two sample products (cement + crude
palm oil) and the global LCA factor library, so the app is explorable
immediately. Interactive API docs: <http://localhost:8006/docs>.

### Frontend

```bash
cd frontend
npm install
npm run dev          # http://localhost:5176 (proxies /api → :8006)
npm run build        # production build
```

### Tests

```bash
source venv/bin/activate
python -m pytest -q       # 68 tests
```

## Architecture

```
backend/
  main.py              FastAPI app, routers, first-run seeding
  database.py          engine/session + portable GUID type
  models.py            6 tables (company, product, lca_stage,
                       lca_result, cbam_assessment, lca_factor)
  schemas.py           Pydantic v2 request/response models
  api/                 products · lca · cbam · epd · scenarios ·
                       factors · export · dashboard
  services/
    lca_engine.py      core LCA, sensitivity, scenario, Sankey  (← carbonsuitenew)
    unit_converter.py  canonical-unit conversion                (← carbonsuitenew)
    data_quality.py    A/B/C/D scoring                          (← carbonsuitenew)
    cbam_calculator.py EU CBAM liability + cost projection       (NEW)
    epd_generator.py   ISO 14025 / EN 15804 EPD + PDF            (NEW)
    export_report.py   full LCA report PDF / Excel
    calc_helpers.py    ORM ↔ calculation glue, industry benchmarks
    seed.py            sample products + global factors
  data/                lca_factors · sea_factors ·
                       cbam_benchmarks · sample_products
frontend/src/
  pages/               Dashboard · Products · LCABuilder · CBAMCalculator ·
                       EPDGenerator · Scenarios · FactorLibrary · Reports · History
  components/charts/   SankeyChart (D3) · HotspotChart · BenchmarkChart · CBAMProjection
```

## Calculation methodology

Footprint is `Σ(amount × emission_factor × allocation_factor)` over the
lifecycle stages inside the active system boundary, normalized to the functional
unit. EN 15804 stage naming (A1–A3 product, A4 transport, B use, C end-of-life)
drives boundary filtering and the EPD module rollup.

- **System boundaries:** cradle-to-gate (A1–A3), cradle-to-grave (A1–C),
  gate-to-gate (A3). The active boundary is always shown — it materially changes
  total CO₂e.
- **CBAM:** liability is charged only on embedded carbon **above** the EU sector
  benchmark, at the EU ETS price. Outputs are in **IDR (primary)** and EUR.
- **Data quality:** every result carries an A/B/C/D grade. Low quality ⇒ low
  confidence in CBAM declarations.

## Notes

- **No auth (MVP):** single-user, single-company mode.
- **EPDs are self-declared** (Type III, unverified). Third-party verification is
  recommended for formal EU market access.
- The Kilnify bridge (importing Scope 1 manufacturing data for cement) is a
  documented stretch goal, not implemented in v1.

---

*Part of the Lunavia ESG Suite — "What's our product's carbon footprint, and
what does it cost us at the EU border?"*

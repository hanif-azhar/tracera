# TRACERA — Product Carbon Footprint & LCA Platform
## GUIDELINES.md for Claude Code

---

## 1. Project Overview

**Tracera** is a product carbon footprint and lifecycle assessment (LCA) platform — the "what's our product's footprint?" layer of the Lunavia ESG Suite.

### Position in Lunavia Suite
```
Emitly    → How much do we emit?         (MEASURE)
Compliya  → Are we compliant?            (COMPLY)
Tracera   → What's our product footprint? (ASSESS)  ← this product
Carvex    → Carbon strategy?             (STRATEGIZE)
```

### Core Value Proposition
Unlike company-level carbon accounting (Emitly), Tracera measures **product-level** carbon footprint — how much CO₂e is embedded in each unit of product across its full lifecycle. Critical for EU CBAM compliance, EPD generation, eco-labeling, and supply chain disclosure requirements.

### Origin
Tracera is a **full rebuild** of two existing Streamlit prototypes onto the Lunavia stack:
- `carbonsuitenew/` — Full LCA engine, allocation methods, scenario planner, compliance outputs
- `lca-visualizer/` — Product phase visualization, Sankey diagrams, impact charts

**This is a migration + enhancement job.** The core LCA math is proven. New additions: CBAM calculator, EPD generator, ISO 14067 alignment, Kilnify data bridge, Indonesian supply chain factors.

---

## 2. Tech Stack

```
Backend:    Python 3.11+ · FastAPI · SQLAlchemy · Pydantic v2 · Alembic
Database:   PostgreSQL (SQLite for local dev)
Frontend:   React 18 · Vite · Tailwind CSS · shadcn/ui · Recharts · D3.js
Testing:    pytest · httpx
Export:     reportlab (PDF) · openpyxl (Excel)
Port:       8006 (backend) · 5176 (frontend dev)
```

---

## 3. Directory Structure

```
tracera/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── api/
│   │   ├── products.py          # Product CRUD
│   │   ├── lca.py               # LCA calculation endpoints
│   │   ├── cbam.py              # CBAM cost calculator
│   │   ├── epd.py               # EPD generator
│   │   ├── factors.py           # LCA factor library
│   │   ├── scenarios.py         # Scenario + target planner
│   │   └── export.py            # PDF/Excel/EPD export
│   ├── services/
│   │   ├── lca_engine.py        # Core LCA calc (from carbonsuitenew)
│   │   ├── cbam_calculator.py   # NEW — EU CBAM tariff calc
│   │   ├── epd_generator.py     # NEW — ISO 14025 EPD output
│   │   ├── unit_converter.py    # From carbonsuitenew
│   │   └── data_quality.py      # From carbonsuitenew
│   ├── data/
│   │   ├── lca_factors.json     # Background LCA emission factors
│   │   ├── sea_factors.json     # Indonesian supply chain factors (NEW)
│   │   ├── cbam_benchmarks.json # EU CBAM sector benchmarks (NEW)
│   │   └── sample_products.json # Sample products (from lca-visualizer)
│   └── alembic/
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Products.jsx       # Product portfolio management
│   │   │   ├── LCABuilder.jsx     # Build product LCA stage by stage
│   │   │   ├── CBAMCalculator.jsx # NEW — EU CBAM exposure
│   │   │   ├── EPDGenerator.jsx   # NEW — EPD document builder
│   │   │   ├── Scenarios.jsx      # Target + scenario planner
│   │   │   ├── FactorLibrary.jsx  # LCA factor CRUD
│   │   │   ├── Reports.jsx
│   │   │   └── History.jsx
│   │   ├── components/
│   │   │   ├── charts/
│   │   │   │   ├── SankeyChart.jsx      # Flow diagram
│   │   │   │   ├── HotspotChart.jsx     # Waterfall hotspot
│   │   │   │   ├── BenchmarkChart.jsx   # vs industry average
│   │   │   │   └── CBAMProjection.jsx   # CBAM cost over time
│   │   │   └── ui/
│   │   ├── api.js
│   │   └── App.jsx
├── tests/
│   ├── test_lca_engine.py        # Ported from carbonsuitenew
│   ├── test_unit_conversion.py   # Ported from carbonsuitenew
│   ├── test_excel_parser.py      # Ported from carbonsuitenew
│   ├── test_scenario.py          # Ported from carbonsuitenew
│   ├── test_storage.py           # Ported from carbonsuitenew
│   ├── test_cbam_calculator.py   # NEW
│   ├── test_epd_generator.py     # NEW
│   └── test_api.py               # FastAPI endpoint tests
├── requirements.txt
├── README.md
└── GUIDELINES.md
```

---

## 4. Database Schema

### 4.1 Company
```python
class Company(Base):
    __tablename__ = "company"
    id           = Column(UUID, primary_key=True, default=uuid4)
    name         = Column(String, nullable=False)
    industry     = Column(String)
    country      = Column(String, default="Indonesia")
    created_at   = Column(DateTime, default=datetime.utcnow)
```

### 4.2 Product
The core entity — one product = one LCA study.
```python
class Product(Base):
    __tablename__ = "product"
    id                    = Column(UUID, primary_key=True, default=uuid4)
    company_id            = Column(UUID, ForeignKey("company.id"), nullable=False)
    name                  = Column(String, nullable=False)   # "Semen Merah Putih OPC 43"
    category              = Column(String)                   # cement, palm_oil, textile, etc
    functional_unit       = Column(String)                   # "1 tonne of cement"
    functional_unit_amount= Column(Float, default=1.0)
    system_boundary       = Column(String, default="cradle_to_gate")
    # cradle_to_gate / cradle_to_grave / gate_to_gate
    reference_year        = Column(Integer)
    description           = Column(Text)
    created_at            = Column(DateTime, default=datetime.utcnow)
```

### 4.3 LCAStage
Individual lifecycle stages for a product.
```python
class LCAStage(Base):
    __tablename__ = "lca_stage"
    id                = Column(UUID, primary_key=True, default=uuid4)
    product_id        = Column(UUID, ForeignKey("product.id"), nullable=False)
    stage_name        = Column(String, nullable=False)
    # A1_raw_materials / A2_transport / A3_manufacturing /
    # A4_transport_to_site / B_use / C_end_of_life
    material_name     = Column(String)
    amount            = Column(Float, nullable=False)
    unit              = Column(String, nullable=False)
    emission_factor   = Column(Float, nullable=False)   # kgCO2e per unit
    ef_unit           = Column(String)                  # kgCO2e/tonne etc
    ef_source         = Column(String)                  # Ecoinvent 3.9, DEFRA 2024 etc
    allocation_factor = Column(Float, default=1.0)      # 0-1 for co-product allocation
    co2e_kgco2e       = Column(Float)                   # calculated: amount × ef × allocation
    energy_mj         = Column(Float)                   # optional energy impact
    water_liters      = Column(Float)                   # optional water impact
    notes             = Column(Text)
```

### 4.4 LCAResult
Pre-calculated totals per product per run.
```python
class LCAResult(Base):
    __tablename__ = "lca_result"
    id                          = Column(UUID, primary_key=True, default=uuid4)
    product_id                  = Column(UUID, ForeignKey("product.id"), nullable=False)
    total_co2e_kgco2e           = Column(Float)   # total per functional unit
    total_energy_mj             = Column(Float)
    total_water_liters          = Column(Float)
    hotspot_stage               = Column(String)  # which stage dominates
    hotspot_pct                 = Column(Float)   # % of total
    benchmark_co2e              = Column(Float)   # industry average for comparison
    benchmark_source            = Column(String)
    inputs_json                 = Column(JSON)    # full stage snapshot
    calculated_at               = Column(DateTime, default=datetime.utcnow)
```

### 4.5 CBAMAssessment
EU Carbon Border Adjustment Mechanism exposure calculation.
```python
class CBAMAssessment(Base):
    __tablename__ = "cbam_assessment"
    id                      = Column(UUID, primary_key=True, default=uuid4)
    product_id              = Column(UUID, ForeignKey("product.id"), nullable=False)
    export_volume_tonnes    = Column(Float, nullable=False)
    embedded_carbon_kgco2e  = Column(Float, nullable=False)  # from LCAResult
    eu_carbon_price_eur     = Column(Float, default=55.0)    # current EU ETS price
    eu_benchmark_kgco2e     = Column(Float)                  # EU sector benchmark
    cbam_liability_eur      = Column(Float)                  # calculated
    cbam_liability_idr      = Column(Float)                  # calculated
    assessment_year         = Column(Integer)
    notes                   = Column(Text)
    created_at              = Column(DateTime, default=datetime.utcnow)
```

### 4.6 LCAFactor
User-managed LCA emission factor library.
```python
class LCAFactor(Base):
    __tablename__ = "lca_factor"
    id            = Column(UUID, primary_key=True, default=uuid4)
    company_id    = Column(UUID, ForeignKey("company.id"), nullable=True)
    # NULL = global factor
    name          = Column(String, nullable=False)
    category      = Column(String)       # material, energy, transport, waste
    stage         = Column(String)       # which LCA stage it applies to
    factor_value  = Column(Float, nullable=False)
    unit          = Column(String)       # kgCO2e/tonne, kgCO2e/kWh etc
    region        = Column(String)       # Indonesia, SEA, Global
    year          = Column(Integer)
    source        = Column(String)       # Ecoinvent 3.9, DEFRA 2024 etc
    notes         = Column(Text)
    created_at    = Column(DateTime, default=datetime.utcnow)
```

---

## 5. Calculation Specifications

> **CRITICAL:** Core LCA math migrated from carbonsuitenew. Do not change proven calculations — wrap in FastAPI services.

### 5.1 Core LCA Calculation (from carbonsuitenew)
```python
def calculate_lca(
    stages: list[dict],          # LCAStage objects
    functional_unit: float = 1.0,
    system_boundary: str = "cradle_to_gate"
) -> dict:
    # Filter stages by system boundary
    BOUNDARY_STAGES = {
        "cradle_to_gate":  ["A1", "A2", "A3"],
        "cradle_to_grave": ["A1", "A2", "A3", "A4", "B", "C"],
        "gate_to_gate":    ["A3"],
    }
    active_stages = [s for s in stages
                     if any(s["stage_name"].startswith(b)
                            for b in BOUNDARY_STAGES[system_boundary])]

    results = []
    total_co2e = 0.0
    total_energy = 0.0
    total_water = 0.0

    for stage in active_stages:
        co2e = stage["amount"] * stage["emission_factor"] * stage["allocation_factor"]
        total_co2e   += co2e
        total_energy += stage.get("energy_mj", 0)
        total_water  += stage.get("water_liters", 0)
        results.append({
            "stage":        stage["stage_name"],
            "material":     stage["material_name"],
            "co2e_kgco2e":  co2e,
            "pct_of_total": 0,  # calculated below
        })

    # Calculate hotspot percentages
    for r in results:
        r["pct_of_total"] = (r["co2e_kgco2e"] / total_co2e * 100) if total_co2e > 0 else 0

    # Identify hotspot
    hotspot = max(results, key=lambda x: x["co2e_kgco2e"]) if results else None

    # Normalize to functional unit
    co2e_per_fu = total_co2e / functional_unit

    return {
        "total_co2e_kgco2e":   total_co2e,
        "co2e_per_functional_unit": co2e_per_fu,
        "total_energy_mj":     total_energy,
        "total_water_liters":  total_water,
        "stage_breakdown":     results,
        "hotspot_stage":       hotspot["stage"] if hotspot else None,
        "hotspot_pct":         hotspot["pct_of_total"] if hotspot else 0,
        "system_boundary":     system_boundary,
    }
```

### 5.2 Sensitivity Analysis (from carbonsuitenew)
```python
def sensitivity_analysis(
    stages: list[dict],
    variation_pct: float = 0.10  # ±10% default
) -> dict:
    base_result  = calculate_lca(stages)
    base_co2e    = base_result["total_co2e_kgco2e"]

    sensitivities = []
    for i, stage in enumerate(stages):
        # Vary this stage's emission factor by ±variation_pct
        stages_high = stages.copy()
        stages_low  = stages.copy()
        stages_high[i] = {**stage, "emission_factor": stage["emission_factor"] * (1 + variation_pct)}
        stages_low[i]  = {**stage, "emission_factor": stage["emission_factor"] * (1 - variation_pct)}

        high_co2e = calculate_lca(stages_high)["total_co2e_kgco2e"]
        low_co2e  = calculate_lca(stages_low)["total_co2e_kgco2e"]

        sensitivities.append({
            "stage":          stage["stage_name"],
            "material":       stage["material_name"],
            "base_co2e":      base_co2e,
            "high_co2e":      high_co2e,
            "low_co2e":       low_co2e,
            "sensitivity_pct": (high_co2e - low_co2e) / base_co2e * 100,
        })

    return {
        "base_co2e":       base_co2e,
        "variation_pct":   variation_pct,
        "sensitivities":   sorted(sensitivities,
                                  key=lambda x: x["sensitivity_pct"],
                                  reverse=True),
    }
```

### 5.3 CBAM Calculator (NEW)
```python
def calculate_cbam(
    embedded_carbon_kgco2e_per_tonne: float,
    export_volume_tonnes: float,
    eu_carbon_price_eur: float = 55.0,
    eu_benchmark_kgco2e_per_tonne: float = None,
    product_category: str = "cement",
    eur_to_idr: float = 18000.0
) -> dict:
    # EU CBAM benchmarks per sector (kgCO2e/tonne)
    EU_BENCHMARKS = {
        "cement":      766.0,   # EU ETS benchmark for cement
        "steel":       1328.0,
        "aluminium":   1514.0,
        "fertilizer":  1559.0,
        "hydrogen":    5.5,     # kgCO2e/kg
    }

    benchmark = eu_benchmark_kgco2e_per_tonne or EU_BENCHMARKS.get(product_category, 0)

    # Total embedded carbon in exports
    total_embedded_tco2e = embedded_carbon_kgco2e_per_tonne * export_volume_tonnes / 1000

    # CBAM liability = (embedded - benchmark) × carbon price
    # Only pay for carbon ABOVE the EU benchmark
    excess_tco2e     = max(0, total_embedded_tco2e - (benchmark * export_volume_tonnes / 1000))
    cbam_liability_eur = excess_tco2e * eu_carbon_price_eur
    cbam_liability_idr = cbam_liability_eur * eur_to_idr

    # Carbon intensity vs benchmark
    intensity_vs_benchmark = (
        (embedded_carbon_kgco2e_per_tonne - benchmark) / benchmark * 100
        if benchmark > 0 else 0
    )

    return {
        "product_category":              product_category,
        "embedded_carbon_kgco2e_per_t":  embedded_carbon_kgco2e_per_tonne,
        "eu_benchmark_kgco2e_per_t":     benchmark,
        "export_volume_tonnes":          export_volume_tonnes,
        "total_embedded_tco2e":          total_embedded_tco2e,
        "excess_above_benchmark_tco2e":  excess_tco2e,
        "cbam_liability_eur":            cbam_liability_eur,
        "cbam_liability_idr":            cbam_liability_idr,
        "eu_carbon_price_eur":           eu_carbon_price_eur,
        "intensity_vs_benchmark_pct":    intensity_vs_benchmark,
        "cbam_exempt":                   excess_tco2e == 0,
    }
```

### 5.4 Scenario + Target Planner (from carbonsuitenew)
```python
def calculate_scenario(
    base_stages: list[dict],
    reductions: dict,   # {stage_name: reduction_pct}
    target_co2e: float = None
) -> dict:
    base_result = calculate_lca(base_stages)
    base_co2e   = base_result["total_co2e_kgco2e"]

    # Apply reductions
    scenario_stages = []
    for stage in base_stages:
        reduction = reductions.get(stage["stage_name"], 0)
        scenario_stages.append({
            **stage,
            "emission_factor": stage["emission_factor"] * (1 - reduction / 100)
        })

    scenario_result = calculate_lca(scenario_stages)
    scenario_co2e   = scenario_result["total_co2e_kgco2e"]

    reduction_achieved = (base_co2e - scenario_co2e) / base_co2e * 100 if base_co2e > 0 else 0
    target_met = scenario_co2e <= target_co2e if target_co2e else None

    return {
        "base_co2e_kgco2e":       base_co2e,
        "scenario_co2e_kgco2e":   scenario_co2e,
        "reduction_kgco2e":       base_co2e - scenario_co2e,
        "reduction_pct":          reduction_achieved,
        "target_co2e":            target_co2e,
        "target_met":             target_met,
        "stage_breakdown":        scenario_result["stage_breakdown"],
    }
```

### 5.5 Data Quality Scoring (from carbonsuitenew)
```python
def score_data_quality(stages: list[dict]) -> dict:
    total       = len(stages)
    if total == 0:
        return {"score": 0, "issues": []}

    issues = []
    missing     = sum(1 for s in stages if not s.get("emission_factor"))
    negatives   = sum(1 for s in stages if s.get("amount", 0) < 0)
    no_source   = sum(1 for s in stages if not s.get("ef_source"))
    estimated   = sum(1 for s in stages if s.get("data_type") == "estimated")

    if missing:   issues.append(f"{missing} stage(s) missing emission factor")
    if negatives: issues.append(f"{negatives} stage(s) with negative amounts")
    if no_source: issues.append(f"{no_source} stage(s) missing factor source")
    if estimated: issues.append(f"{estimated} stage(s) using estimated data")

    score = max(0, 100 - (missing * 20) - (negatives * 15) - (no_source * 10) - (estimated * 5))

    return {
        "score":         score,
        "total_stages":  total,
        "issues":        issues,
        "grade":         "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D",
    }
```

---

## 6. API Endpoints

### Products
```
POST   /api/companies                       Create company
POST   /api/companies/{id}/products         Create product
GET    /api/companies/{id}/products         List products
GET    /api/products/{id}                   Get product detail
PUT    /api/products/{id}                   Update product
DELETE /api/products/{id}                   Delete product
```

### LCA
```
POST   /api/products/{id}/stages            Add LCA stage
GET    /api/products/{id}/stages            List stages
PUT    /api/stages/{id}                     Update stage
DELETE /api/stages/{id}                     Delete stage
POST   /api/products/{id}/calculate         Run LCA calculation
POST   /api/products/{id}/sensitivity       Sensitivity analysis
GET    /api/products/{id}/results           Get latest result
```

### CBAM
```
POST   /api/products/{id}/cbam              Calculate CBAM exposure
GET    /api/products/{id}/cbam              Get CBAM assessments
GET    /api/cbam/benchmarks                 List EU CBAM benchmarks
```

### EPD
```
POST   /api/products/{id}/epd               Generate EPD
GET    /api/products/{id}/epd               Get EPD data
POST   /api/products/{id}/epd/export        Export EPD as PDF
```

### Scenarios
```
POST   /api/products/{id}/scenarios         Create scenario
GET    /api/products/{id}/scenarios         List scenarios
POST   /api/products/{id}/scenarios/compare Compare scenarios
```

### Factor Library
```
GET    /api/factors                         List all factors
POST   /api/factors                         Create factor
PUT    /api/factors/{id}                    Update factor
DELETE /api/factors/{id}                    Delete factor
GET    /api/factors/search                  Search by category/stage
```

### Export
```
POST   /api/products/{id}/export/pdf        Full LCA report PDF
POST   /api/products/{id}/export/excel      Full LCA workbook
POST   /api/products/{id}/export/epd-pdf    EPD document PDF
GET    /api/products/{id}/export/json       Full JSON snapshot
```

### Dashboard
```
GET    /api/dashboard/{company_id}          Portfolio summary
```

---

## 7. Frontend Pages

### Dashboard (`/dashboard`)
```
KPI Cards:
→ Total products assessed
→ Average carbon footprint (kgCO2e/functional unit)
→ Total CBAM exposure (EUR + IDR)
→ Products above EU benchmark (count)
→ Data quality average score

Charts:
→ Product portfolio comparison (bar)
→ CBAM exposure by product (horizontal bar)
→ Hotspot stage distribution (pie)
```

### Products (`/products`)
```
→ Product portfolio table
→ Create new product (name, category, functional unit, system boundary)
→ Import from CSV/Excel
→ Quick view: footprint + CBAM status per product
→ Sample products: Cement, Palm Oil, T-shirt, Steel (pre-loaded)
```

### LCA Builder (`/products/:id/lca`)
```
Stage-by-stage builder:
→ Add stages manually (stage name, material, amount, unit, EF)
→ Import from Excel (multi-sheet, from carbonsuitenew)
→ System boundary selector (cradle-to-gate/grave/gate-to-gate)
→ Allocation factor per stage
→ Real-time CO2e calculation as stages added

Results panel:
→ Total kgCO2e per functional unit
→ Stage breakdown table + %
→ Hotspot identification
→ Data quality score + grade
→ Sankey diagram (D3.js flow visualization)
→ Hotspot waterfall chart (Recharts)
→ Benchmark comparison (your product vs industry avg)
→ Sensitivity analysis chart
→ Save run button
```

### CBAM Calculator (`/cbam`) — NEW
```
Inputs:
→ Select product (from portfolio)
→ Export volume to EU (tonnes/year)
→ EU carbon price (default €55/t, editable)
→ Product category (cement/steel/aluminium/fertilizer)

Outputs:
→ Total embedded carbon in exports
→ EU benchmark comparison
→ Excess above benchmark
→ CBAM liability (EUR + IDR)
→ "CBAM Exempt" badge if below benchmark
→ CBAM cost projection chart (5 years, 3 carbon price scenarios)
→ "What-if" slider: what footprint needed to be CBAM exempt?

Key message displayed:
"Your cement exports to EU cost you 
 Rp X per year in CBAM tariffs.
 Reducing embedded carbon by Y% 
 would save Rp Z annually."
```

### EPD Generator (`/products/:id/epd`) — NEW
```
ISO 14025 / ISO 14067 aligned output:

EPD Summary Card:
→ Product name + manufacturer
→ Functional unit
→ System boundary
→ Reference year
→ Total GWP (kgCO2e per functional unit)
→ Data quality grade
→ Third-party verification status (manual flag)

Stage breakdown table (EN 15804 format):
→ A1-A3: Product stage
→ A4:    Transport to site
→ B:     Use stage
→ C:     End of life

Export as:
→ PDF (formatted EPD document)
→ JSON (machine-readable for supply chain sharing)

Note: This is a self-declared EPD.
Third-party verification recommended for
formal EU market access.
```

### Scenarios (`/products/:id/scenarios`)
```
→ Create reduction scenarios per stage
→ Set target kgCO2e per functional unit
→ Baseline vs scenario comparison chart
→ Target met/not met indicator
→ Which stages to prioritize for reduction
→ Save scenario set
```

### Factor Library (`/factors`)
```
→ Search/filter by category, stage, region, year
→ Add custom factors (company-specific or global)
→ Built-in factors: Ecoinvent 3.9, DEFRA 2024,
  Indonesian supply chain factors
→ CSV download
→ Source citation per factor
```

### Reports (`/reports`)
```
→ Select product + run
→ Full LCA PDF report
→ EPD PDF export
→ Excel workbook
→ JSON snapshot
→ CBAM assessment PDF
```

### History (`/history`)
```
→ All saved runs
→ Filter by product / date
→ Compare two runs (delta view)
→ Track footprint improvement over time
```

---

## 8. Data Files

### `lca_factors.json` — Background LCA factors
```json
{
  "materials": [
    {"name": "limestone", "factor": 0.006, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9", "year": 2023},
    {"name": "gypsum", "factor": 0.014, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9", "year": 2023},
    {"name": "fly_ash", "factor": 0.004, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9 (economic allocation)", "year": 2023},
    {"name": "ggbfs_slag", "factor": 0.080, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9 (granulation+grinding)", "year": 2023},
    {"name": "steel_crude", "factor": 2.400, "unit": "kgCO2e/kg", "source": "worldsteel LCI 2022", "year": 2022},
    {"name": "palm_oil_cpo", "factor": 0.420, "unit": "kgCO2e/kg", "source": "RSPO 2022", "year": 2022},
    {"name": "cotton_fiber", "factor": 5.900, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9", "year": 2023},
    {"name": "plastic_pet", "factor": 3.400, "unit": "kgCO2e/kg", "source": "Ecoinvent 3.9", "year": 2023}
  ],
  "energy": [
    {"name": "coal_combustion", "factor": 2.424, "unit": "kgCO2e/kg", "source": "IPCC 2006", "year": 2006},
    {"name": "natural_gas", "factor": 2.020, "unit": "kgCO2e/m3", "source": "IPCC 2006", "year": 2006},
    {"name": "electricity_java_bali", "factor": 0.850, "unit": "kgCO2e/kWh", "source": "PLN RUPTL 2023", "year": 2023},
    {"name": "electricity_sumatra", "factor": 0.790, "unit": "kgCO2e/kWh", "source": "PLN RUPTL 2023", "year": 2023},
    {"name": "electricity_kalimantan", "factor": 0.920, "unit": "kgCO2e/kWh", "source": "PLN RUPTL 2023", "year": 2023}
  ],
  "transport": [
    {"name": "truck_heavy", "factor": 0.062, "unit": "kgCO2e/tonne_km", "source": "DEFRA 2024", "year": 2024},
    {"name": "train_freight", "factor": 0.028, "unit": "kgCO2e/tonne_km", "source": "DEFRA 2024", "year": 2024},
    {"name": "ship_handysize", "factor": 0.011, "unit": "kgCO2e/tonne_km", "source": "DEFRA 2024", "year": 2024},
    {"name": "ship_container", "factor": 0.015, "unit": "kgCO2e/tonne_km", "source": "DEFRA 2024", "year": 2024}
  ]
}
```

### `sea_factors.json` — Indonesian supply chain factors (NEW)
```json
{
  "palm_oil": {
    "land_use_change": 3.500,
    "fertilizer_upstream": 0.180,
    "mill_processing": 0.120,
    "transport_java": 0.045,
    "source": "RSPO GHG Calculator 2022 + local adaptation"
  },
  "coal_mining_indonesia": {
    "mining_emissions": 0.045,
    "unit": "kgCO2e/kg_coal",
    "source": "Kementerian ESDM 2023"
  },
  "pelabuhan_tanjung_priok": {
    "port_handling": 0.008,
    "unit": "kgCO2e/tonne",
    "source": "Pelindo 2023 estimate"
  }
}
```

### `cbam_benchmarks.json` — EU CBAM sector benchmarks (NEW)
```json
{
  "cement": {
    "benchmark_kgco2e_per_tonne": 766,
    "product_description": "Grey cement clinker and cement",
    "cn_codes": ["2523"],
    "eu_ets_benchmark_year": 2021,
    "source": "EU CBAM Regulation 2023/956"
  },
  "steel": {
    "benchmark_kgco2e_per_tonne": 1328,
    "product_description": "Iron and steel products",
    "cn_codes": ["7206", "7207", "7208"],
    "source": "EU CBAM Regulation 2023/956"
  },
  "aluminium": {
    "benchmark_kgco2e_per_tonne": 1514,
    "source": "EU CBAM Regulation 2023/956"
  },
  "fertilizer": {
    "benchmark_kgco2e_per_tonne": 1559,
    "source": "EU CBAM Regulation 2023/956"
  }
}
```

### `sample_products.json` — Pre-loaded sample products (from lca-visualizer)
```json
[
  {
    "name": "Ordinary Portland Cement",
    "category": "cement",
    "functional_unit": "1 tonne",
    "stages": [
      {"stage": "A1_raw_materials", "material": "Limestone", "amount": 1350, "unit": "kg", "ef": 0.006},
      {"stage": "A1_raw_materials", "material": "Clay", "amount": 200, "unit": "kg", "ef": 0.003},
      {"stage": "A1_raw_materials", "material": "Gypsum", "amount": 40, "unit": "kg", "ef": 0.014},
      {"stage": "A3_manufacturing", "material": "Kiln fuel (coal)", "amount": 120, "unit": "kg", "ef": 2.424},
      {"stage": "A3_manufacturing", "material": "Electricity (Java-Bali)", "amount": 110, "unit": "kWh", "ef": 0.850},
      {"stage": "A2_transport", "material": "Raw material transport", "amount": 50, "unit": "tonne_km", "ef": 0.062}
    ]
  },
  {
    "name": "Crude Palm Oil (CPO)",
    "category": "palm_oil",
    "functional_unit": "1 tonne CPO",
    "stages": [
      {"stage": "A1_raw_materials", "material": "Fresh Fruit Bunch", "amount": 4500, "unit": "kg", "ef": 0.042},
      {"stage": "A3_manufacturing", "material": "Mill electricity", "amount": 45, "unit": "kWh", "ef": 0.850},
      {"stage": "A3_manufacturing", "material": "Mill fuel", "amount": 15, "unit": "kg", "ef": 2.424},
      {"stage": "A2_transport", "material": "FFB transport", "amount": 120, "unit": "tonne_km", "ef": 0.062}
    ]
  }
]
```

---

## 9. Test Requirements

Port all carbonsuitenew tests + add new ones:

```
test_lca_engine.py
→ test_basic_lca_calculation()
→ test_cradle_to_gate_boundary()
→ test_cradle_to_grave_boundary()
→ test_allocation_factor_applied()
→ test_hotspot_identification()
→ test_co2e_per_functional_unit()

test_sensitivity_analysis.py
→ test_sensitivity_range()
→ test_sensitivity_ranking()

test_cbam_calculator.py (NEW)
→ test_cbam_above_benchmark()
→ test_cbam_below_benchmark_exempt()
→ test_cbam_cement_defaults()
→ test_cbam_liability_calculation()
→ test_cbam_eur_to_idr_conversion()

test_scenario.py
→ test_scenario_reduction()
→ test_target_met()
→ test_target_not_met()

test_data_quality.py
→ test_missing_ef_penalty()
→ test_no_source_penalty()
→ test_perfect_score()
→ test_grade_assignment()

test_unit_conversion.py
→ test_mass_conversion()
→ test_energy_conversion()
→ test_distance_conversion()
→ test_unknown_unit_flagged()

test_epd_generator.py (NEW)
→ test_epd_structure()
→ test_epd_stage_totals()
→ test_epd_pdf_magic_bytes()

test_api.py
→ test_create_product()
→ test_calculate_lca()
→ test_cbam_endpoint()
→ test_export_pdf()
→ test_export_json()
```

**Target: minimum 55 tests passing before v1 complete.**

---

## 10. Build Sequence

```
Phase 1 — Foundation (Day 1)
☐ Project scaffold (FastAPI + React + Vite)
☐ Database models (6 tables)
☐ Alembic migrations
☐ Port lca_engine.py from carbonsuitenew
☐ Port unit_converter.py from carbonsuitenew
☐ Port data_quality.py from carbonsuitenew
☐ Load data files (lca_factors, sea_factors, cbam_benchmarks, sample_products)

Phase 2 — Backend API (Day 2)
☐ Company + Product CRUD
☐ LCA Stage CRUD
☐ POST /products/{id}/calculate
☐ POST /products/{id}/sensitivity
☐ POST /products/{id}/cbam (NEW)
☐ POST /products/{id}/epd (NEW)
☐ Scenario endpoints
☐ Export endpoints (PDF/Excel/JSON)
☐ Dashboard summary endpoint

Phase 3 — Frontend (Day 3-4)
☐ App scaffold + routing
☐ Dashboard page
☐ Products portfolio page
☐ LCA Builder (stage-by-stage + Sankey)
☐ CBAM Calculator page (NEW)
☐ EPD Generator page (NEW)
☐ Scenarios page
☐ Factor Library page
☐ Reports + History pages

Phase 4 — Tests + Polish (Day 5)
☐ Port all carbonsuitenew tests
☐ Add new CBAM + EPD tests
☐ Add API endpoint tests
☐ Run full suite — target 55+ passing
☐ README.md
☐ Verify frontend builds clean
```

---

## 11. Important Notes for Claude Code

1. **Two source repos:** Reference both `carbonsuitenew/` (LCA engine, unit conversion, data quality, scenario planner, tests) AND `lca-visualizer/` (product phase visualization, Sankey chart structure). Migrate proven logic from both.

2. **CBAM is NEW:** Does not exist in either source repo. Build fresh from `calculate_cbam()` spec above. Use `cbam_benchmarks.json` for EU sector defaults.

3. **EPD is NEW:** Does not exist in source repos. Build EPD structure following ISO 14025 / EN 15804 stage naming (A1-A3, A4, B, C). Output as structured JSON + formatted PDF.

4. **Sankey diagram:** Use D3.js for the Sankey flow visualization (stage → material → CO2e flow). Reference lca-visualizer for the flow data structure.

5. **Sample products:** Pre-load the cement and palm oil sample products from `sample_products.json` on first run. These let users explore without entering data.

6. **IDR everywhere:** All monetary outputs (CBAM liability) in IDR as primary, EUR as secondary.

7. **System boundary matters:** Always display which system boundary is active (cradle-to-gate/grave/gate-to-gate). This affects total CO2e significantly and must be clear to the user.

8. **Data quality grade:** Always show the data quality score (A/B/C/D) prominently on LCA results. Low quality data = low confidence in CBAM declarations.

9. **Port number:** Backend = 8006, Frontend dev = 5176.

10. **No auth for MVP:** Single-user, single-company mode for v1.

11. **Kilnify bridge (stretch goal):** If time permits, add a "Import from Kilnify" button on LCA Builder for cement products — pulls Scope 1 manufacturing data from Kilnify API (port 8004). This is optional for v1.

---

## 12. Definition of Done (v1)

```
✅ All 6 database models working
✅ LCA calculation correct (matches carbonsuitenew)
✅ CBAM calculator working with EU benchmarks
✅ EPD generator producing structured output
✅ Sankey diagram rendering
✅ Hotspot chart rendering
✅ All API endpoints returning correct data
✅ All 9 frontend pages rendering
✅ PDF + Excel + JSON export working
✅ 55+ tests passing
✅ Frontend builds clean
✅ Sample products pre-loaded
✅ Runs correctly on port 8006
```

---

## 13. SEA Market Context (for domain accuracy)

```
Why Tracera matters for Indonesia RIGHT NOW:

EU CBAM Timeline:
→ 2023-2025: Transitional phase (reporting only)
→ 2026:      Full CBAM payments begin
→ Cement, steel, aluminium, fertilizer first

Indonesian exporters at risk:
→ PT Semen Indonesia — exports to ASEAN + beyond
→ PT Krakatau Steel — steel exports
→ PT Pupuk Indonesia — fertilizer exports
→ Palm oil sector — not yet in CBAM but coming

The Kilnify → Tracera natural upsell:
→ Cemindo uses Kilnify for company emissions ✅
→ Cemindo needs Tracera for product footprint
→ For CBAM declaration of exported cement
→ Same client, natural next product 🔥
```

---

*Tracera is part of the Lunavia ESG Suite.*
*"What's our product's carbon footprint — and what does it cost us at the EU border?"*
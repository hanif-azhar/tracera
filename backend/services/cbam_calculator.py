"""EU Carbon Border Adjustment Mechanism (CBAM) calculator — NEW.

Does not exist in either source prototype. Built fresh from the GUIDELINES.md
§5.3 specification. CBAM liability is charged only on embedded carbon ABOVE the
EU sector benchmark, priced at the EU ETS carbon price. All monetary outputs are
provided in IDR (primary) and EUR (secondary) per GUIDELINES §11 note 6.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

_DATA = Path(__file__).resolve().parents[1] / "data" / "cbam_benchmarks.json"

# Fallback sector benchmarks (kgCO2e/tonne) used when the data file is absent.
EU_BENCHMARKS = {
    "cement": 766.0,      # EU ETS benchmark for cement
    "steel": 1328.0,
    "aluminium": 1514.0,
    "fertilizer": 1559.0,
    "hydrogen": 5.5,      # kgCO2e/kg
}


def load_benchmarks() -> dict:
    """Load EU sector benchmarks from the data file, falling back to defaults."""
    benchmarks = dict(EU_BENCHMARKS)
    if _DATA.exists():
        try:
            data = json.loads(_DATA.read_text())
            for sector, info in data.items():
                value = info.get("benchmark_kgco2e_per_tonne")
                if value is not None:
                    benchmarks[sector] = float(value)
        except (json.JSONDecodeError, AttributeError, ValueError):
            pass
    return benchmarks


def calculate_cbam(
    embedded_carbon_kgco2e_per_tonne: float,
    export_volume_tonnes: float,
    eu_carbon_price_eur: float = 55.0,
    eu_benchmark_kgco2e_per_tonne: Optional[float] = None,
    product_category: str = "cement",
    eur_to_idr: float = 18000.0,
) -> dict:
    """Calculate CBAM exposure for a product exported to the EU."""
    benchmarks = load_benchmarks()
    benchmark = (
        eu_benchmark_kgco2e_per_tonne
        if eu_benchmark_kgco2e_per_tonne is not None
        else benchmarks.get(product_category, 0)
    )

    # Total embedded carbon in exports (tCO2e).
    total_embedded_tco2e = embedded_carbon_kgco2e_per_tonne * export_volume_tonnes / 1000

    # CBAM liability = (embedded − benchmark) × carbon price.
    # Only carbon ABOVE the EU benchmark is charged.
    excess_tco2e = max(
        0, total_embedded_tco2e - (benchmark * export_volume_tonnes / 1000)
    )
    cbam_liability_eur = excess_tco2e * eu_carbon_price_eur
    cbam_liability_idr = cbam_liability_eur * eur_to_idr

    intensity_vs_benchmark = (
        (embedded_carbon_kgco2e_per_tonne - benchmark) / benchmark * 100
        if benchmark > 0
        else 0
    )

    return {
        "product_category": product_category,
        "embedded_carbon_kgco2e_per_t": embedded_carbon_kgco2e_per_tonne,
        "eu_benchmark_kgco2e_per_t": benchmark,
        "export_volume_tonnes": export_volume_tonnes,
        "total_embedded_tco2e": total_embedded_tco2e,
        "excess_above_benchmark_tco2e": excess_tco2e,
        "cbam_liability_eur": cbam_liability_eur,
        "cbam_liability_idr": cbam_liability_idr,
        "eu_carbon_price_eur": eu_carbon_price_eur,
        "intensity_vs_benchmark_pct": intensity_vs_benchmark,
        "cbam_exempt": excess_tco2e == 0,
    }


def cost_projection(
    embedded_carbon_kgco2e_per_tonne: float,
    export_volume_tonnes: float,
    product_category: str = "cement",
    eu_benchmark_kgco2e_per_tonne: Optional[float] = None,
    eur_to_idr: float = 18000.0,
    years: int = 5,
    price_scenarios: Optional[dict[str, float]] = None,
) -> dict:
    """Project CBAM liability over ``years`` for three carbon-price scenarios.

    Carbon prices escalate annually per scenario; the EU CBAM phase-in fully
    applies from 2026 (GUIDELINES §13).
    """
    price_scenarios = price_scenarios or {
        "Low (€45, +5%/yr)": 45.0,
        "Base (€55, +8%/yr)": 55.0,
        "High (€90, +12%/yr)": 90.0,
    }
    growth = {"Low (€45, +5%/yr)": 0.05, "Base (€55, +8%/yr)": 0.08, "High (€90, +12%/yr)": 0.12}

    series = {}
    for label, start_price in price_scenarios.items():
        g = growth.get(label, 0.08)
        points = []
        for y in range(years):
            price = start_price * ((1 + g) ** y)
            result = calculate_cbam(
                embedded_carbon_kgco2e_per_tonne,
                export_volume_tonnes,
                eu_carbon_price_eur=price,
                eu_benchmark_kgco2e_per_tonne=eu_benchmark_kgco2e_per_tonne,
                product_category=product_category,
                eur_to_idr=eur_to_idr,
            )
            points.append(
                {
                    "year": 2026 + y,
                    "carbon_price_eur": round(price, 2),
                    "liability_eur": result["cbam_liability_eur"],
                    "liability_idr": result["cbam_liability_idr"],
                }
            )
        series[label] = points

    return {"scenarios": series, "years": years}


def footprint_for_exempt(
    export_volume_tonnes: float,
    product_category: str = "cement",
    eu_benchmark_kgco2e_per_tonne: Optional[float] = None,
) -> dict:
    """The embedded-carbon intensity needed to be CBAM-exempt (≤ benchmark)."""
    benchmarks = load_benchmarks()
    benchmark = (
        eu_benchmark_kgco2e_per_tonne
        if eu_benchmark_kgco2e_per_tonne is not None
        else benchmarks.get(product_category, 0)
    )
    return {
        "target_intensity_kgco2e_per_t": benchmark,
        "product_category": product_category,
    }

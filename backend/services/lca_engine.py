"""Core LCA calculation engine.

Migrated from carbonsuitenew's proven LCA math (modules/lca.py), re-expressed
against Tracera's product-level stage model and EN 15804 stage naming
(GUIDELINES.md §5.1–5.4). The arithmetic — amount × emission_factor ×
allocation_factor, system-boundary filtering, hotspot identification and
sensitivity — is unchanged from the source prototype.
"""
from __future__ import annotations

from typing import Optional

# EN 15804 lifecycle stages grouped by system boundary. Stage names are matched
# by prefix so "A1_raw_materials", "A3_manufacturing" etc. all resolve cleanly.
BOUNDARY_STAGES = {
    "cradle_to_gate": ["A1", "A2", "A3"],
    "cradle_to_grave": ["A1", "A2", "A3", "A4", "B", "C"],
    "gate_to_gate": ["A3"],
}


def _in_boundary(stage_name: str, system_boundary: str) -> bool:
    prefixes = BOUNDARY_STAGES.get(system_boundary, BOUNDARY_STAGES["cradle_to_gate"])
    return any(str(stage_name).startswith(p) for p in prefixes)


def calculate_lca(
    stages: list[dict],
    functional_unit: float = 1.0,
    system_boundary: str = "cradle_to_gate",
) -> dict:
    """Run the core product LCA calculation.

    Each stage contributes ``amount × emission_factor × allocation_factor`` to
    the total. Stages outside the active system boundary are excluded.
    """
    active_stages = [s for s in stages if _in_boundary(s.get("stage_name", ""), system_boundary)]

    results = []
    total_co2e = 0.0
    total_energy = 0.0
    total_water = 0.0

    for stage in active_stages:
        amount = stage.get("amount", 0) or 0
        ef = stage.get("emission_factor", 0) or 0
        allocation = stage.get("allocation_factor", 1.0)
        if allocation is None:
            allocation = 1.0
        co2e = amount * ef * allocation
        total_co2e += co2e
        total_energy += stage.get("energy_mj") or 0
        total_water += stage.get("water_liters") or 0
        results.append(
            {
                "stage": stage.get("stage_name"),
                "material": stage.get("material_name"),
                "co2e_kgco2e": co2e,
                "pct_of_total": 0,  # calculated below
            }
        )

    # Calculate hotspot percentages.
    for r in results:
        r["pct_of_total"] = (r["co2e_kgco2e"] / total_co2e * 100) if total_co2e > 0 else 0

    # Identify hotspot — the single largest-contributing stage line.
    hotspot = max(results, key=lambda x: x["co2e_kgco2e"]) if results else None

    # Normalize to the functional unit.
    fu = functional_unit if functional_unit else 1.0
    co2e_per_fu = total_co2e / fu

    return {
        "total_co2e_kgco2e": total_co2e,
        "co2e_per_functional_unit": co2e_per_fu,
        "total_energy_mj": total_energy,
        "total_water_liters": total_water,
        "stage_breakdown": results,
        "hotspot_stage": hotspot["stage"] if hotspot else None,
        "hotspot_pct": hotspot["pct_of_total"] if hotspot else 0,
        "system_boundary": system_boundary,
    }


def sensitivity_analysis(
    stages: list[dict],
    variation_pct: float = 0.10,
    functional_unit: float = 1.0,
    system_boundary: str = "cradle_to_gate",
) -> dict:
    """Vary each stage's emission factor by ±``variation_pct`` and rank impact."""
    base_result = calculate_lca(stages, functional_unit, system_boundary)
    base_co2e = base_result["total_co2e_kgco2e"]

    sensitivities = []
    for i, stage in enumerate(stages):
        ef = stage.get("emission_factor", 0) or 0
        stages_high = list(stages)
        stages_low = list(stages)
        stages_high[i] = {**stage, "emission_factor": ef * (1 + variation_pct)}
        stages_low[i] = {**stage, "emission_factor": ef * (1 - variation_pct)}

        high_co2e = calculate_lca(stages_high, functional_unit, system_boundary)["total_co2e_kgco2e"]
        low_co2e = calculate_lca(stages_low, functional_unit, system_boundary)["total_co2e_kgco2e"]

        sensitivities.append(
            {
                "stage": stage.get("stage_name"),
                "material": stage.get("material_name"),
                "base_co2e": base_co2e,
                "high_co2e": high_co2e,
                "low_co2e": low_co2e,
                "sensitivity_pct": (high_co2e - low_co2e) / base_co2e * 100 if base_co2e > 0 else 0,
            }
        )

    return {
        "base_co2e": base_co2e,
        "variation_pct": variation_pct,
        "sensitivities": sorted(
            sensitivities, key=lambda x: x["sensitivity_pct"], reverse=True
        ),
    }


def calculate_scenario(
    base_stages: list[dict],
    reductions: dict,
    target_co2e: Optional[float] = None,
    functional_unit: float = 1.0,
    system_boundary: str = "cradle_to_gate",
) -> dict:
    """Apply per-stage emission-factor reductions and compare against baseline."""
    base_result = calculate_lca(base_stages, functional_unit, system_boundary)
    base_co2e = base_result["total_co2e_kgco2e"]

    scenario_stages = []
    for stage in base_stages:
        reduction = reductions.get(stage.get("stage_name"), 0) or 0
        ef = stage.get("emission_factor", 0) or 0
        scenario_stages.append({**stage, "emission_factor": ef * (1 - reduction / 100)})

    scenario_result = calculate_lca(scenario_stages, functional_unit, system_boundary)
    scenario_co2e = scenario_result["total_co2e_kgco2e"]

    reduction_achieved = (base_co2e - scenario_co2e) / base_co2e * 100 if base_co2e > 0 else 0
    target_met = scenario_co2e <= target_co2e if target_co2e is not None else None

    return {
        "base_co2e_kgco2e": base_co2e,
        "scenario_co2e_kgco2e": scenario_co2e,
        "reduction_kgco2e": base_co2e - scenario_co2e,
        "reduction_pct": reduction_achieved,
        "target_co2e": target_co2e,
        "target_met": target_met,
        "stage_breakdown": scenario_result["stage_breakdown"],
    }


def build_sankey(stage_breakdown: list[dict], system_label: str = "Product System") -> dict:
    """Build node/link data for a D3 Sankey: System → Stage → Material → CO2e.

    Mirrors the flow structure used by lca-visualizer, adapted to the EN 15804
    stage model. Returns ``{"nodes": [...], "links": [...]}`` ready for the
    frontend SankeyChart component.
    """
    nodes: list[dict] = []
    index: dict[str, int] = {}

    def node_id(label: str) -> int:
        if label not in index:
            index[label] = len(nodes)
            nodes.append({"name": label})
        return index[label]

    links: list[dict] = []
    root = node_id(system_label)
    # Aggregate by stage, then break each stage into its material lines.
    stage_totals: dict[str, float] = {}
    for row in stage_breakdown:
        stage_totals[row["stage"]] = stage_totals.get(row["stage"], 0.0) + row["co2e_kgco2e"]

    for stage, total in stage_totals.items():
        if total <= 0:
            continue
        s_idx = node_id(stage)
        links.append({"source": root, "target": s_idx, "value": round(total, 4)})

    for row in stage_breakdown:
        if row["co2e_kgco2e"] <= 0:
            continue
        s_idx = node_id(row["stage"])
        material = row.get("material") or "—"
        # Disambiguate materials that repeat across stages.
        m_label = f"{material} ({row['stage']})"
        m_idx = node_id(m_label)
        links.append({"source": s_idx, "target": m_idx, "value": round(row["co2e_kgco2e"], 4)})

    return {"nodes": nodes, "links": links}

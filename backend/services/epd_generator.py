"""Environmental Product Declaration (EPD) generator — NEW.

Does not exist in either source prototype. Produces an ISO 14025 / ISO 14067
aligned, EN 15804-structured declaration as machine-readable JSON and as a
formatted PDF. This is a SELF-DECLARED EPD — third-party verification is
recommended for formal EU market access (GUIDELINES §7 EPD note).
"""
from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Optional

# EN 15804 module grouping. A1–A3 collapse into the "Product stage".
EN15804_MODULES = [
    ("A1-A3", "Product stage", ["A1", "A2", "A3"]),
    ("A4", "Transport to site", ["A4"]),
    ("B", "Use stage", ["B"]),
    ("C", "End of life", ["C"]),
]


def _module_for(stage_name: str) -> Optional[str]:
    for code, _label, prefixes in EN15804_MODULES:
        if any(str(stage_name).startswith(p) for p in prefixes):
            return code
    return None


def generate_epd(
    product: dict,
    stage_breakdown: list[dict],
    total_gwp: float,
    data_quality: dict,
    manufacturer: str = "",
    verified: bool = False,
) -> dict:
    """Build the structured EPD payload from a product and its LCA breakdown."""
    module_totals = {code: 0.0 for code, _l, _p in EN15804_MODULES}
    for row in stage_breakdown:
        module = _module_for(row.get("stage", ""))
        if module:
            module_totals[module] += row.get("co2e_kgco2e", 0.0)

    modules = [
        {
            "module": code,
            "label": label,
            "gwp_kgco2e": round(module_totals[code], 4),
            "pct_of_total": round(module_totals[code] / total_gwp * 100, 2) if total_gwp else 0,
        }
        for code, label, _p in EN15804_MODULES
    ]

    return {
        "standard": "ISO 14025 / ISO 14067 / EN 15804",
        "declaration_type": "Self-declared EPD (Type III, unverified)",
        "verified": verified,
        "verification_note": (
            "Third-party verification recommended for formal EU market access."
            if not verified
            else "Third-party verified."
        ),
        "generated_at": datetime.utcnow().isoformat(),
        "product": {
            "name": product.get("name"),
            "manufacturer": manufacturer or product.get("manufacturer", ""),
            "category": product.get("category"),
            "functional_unit": product.get("functional_unit"),
            "functional_unit_amount": product.get("functional_unit_amount", 1.0),
            "system_boundary": product.get("system_boundary"),
            "reference_year": product.get("reference_year"),
        },
        "total_gwp_kgco2e": round(total_gwp, 4),
        "data_quality_grade": data_quality.get("grade"),
        "data_quality_score": data_quality.get("score"),
        "modules": modules,
        "stage_breakdown": stage_breakdown,
    }


def export_epd_pdf(epd: dict) -> BytesIO:
    """Render the EPD payload to a formatted PDF document."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title="Environmental Product Declaration")
    styles = getSampleStyleSheet()
    product = epd.get("product", {})

    story = [
        Paragraph("Environmental Product Declaration", styles["Title"]),
        Paragraph(epd.get("standard", ""), styles["Normal"]),
        Spacer(1, 6),
        Paragraph(f"<i>{epd.get('declaration_type', '')}</i>", styles["Normal"]),
        Spacer(1, 16),
    ]

    summary_rows = [
        ["Field", "Value"],
        ["Product", str(product.get("name", "—"))],
        ["Manufacturer", str(product.get("manufacturer") or "—")],
        ["Category", str(product.get("category") or "—")],
        ["Functional unit", str(product.get("functional_unit") or "—")],
        ["System boundary", str(product.get("system_boundary") or "—")],
        ["Reference year", str(product.get("reference_year") or "—")],
        ["Total GWP (kgCO₂e / FU)", f"{epd.get('total_gwp_kgco2e', 0):,.3f}"],
        ["Data quality grade", str(epd.get("data_quality_grade", "—"))],
        ["Verification", "Verified" if epd.get("verified") else "Self-declared (unverified)"],
    ]
    summary = Table(summary_rows, hAlign="LEFT", colWidths=[2.2 * inch, 3.6 * inch])
    summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDEAF6")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    story.extend([Paragraph("Declaration Summary", styles["Heading3"]), summary, Spacer(1, 14)])

    module_rows = [["Module (EN 15804)", "Life cycle stage", "GWP (kgCO₂e)", "% of total"]]
    for m in epd.get("modules", []):
        module_rows.append(
            [m["module"], m["label"], f"{m['gwp_kgco2e']:,.3f}", f"{m['pct_of_total']:.1f}%"]
        )
    module_rows.append(["Total", "", f"{epd.get('total_gwp_kgco2e', 0):,.3f}", "100.0%"])
    module_table = Table(
        module_rows, hAlign="LEFT", colWidths=[1.3 * inch, 2.3 * inch, 1.4 * inch, 0.9 * inch]
    )
    module_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EFE6")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
            ]
        )
    )
    story.extend(
        [Paragraph("Global Warming Potential by Module", styles["Heading3"]), module_table, Spacer(1, 14)]
    )

    story.append(Paragraph("Methodology & Notes", styles["Heading3"]))
    story.append(
        Paragraph(
            "This declaration follows ISO 14025 / ISO 14067 principles and the EN 15804 "
            "modular structure. Results are expressed per declared functional unit. "
            + epd.get("verification_note", ""),
            styles["Normal"],
        )
    )

    doc.build(story)
    buffer.seek(0)
    return buffer

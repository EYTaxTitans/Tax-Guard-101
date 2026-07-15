from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, Image


def _build_sample_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    import_data = pd.DataFrame(
        {
            "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
            "import_value": [120, 145, 132, 158, 170, 190],
            "customs_duty": [14, 17, 15, 19, 21, 25],
            "import_vat": [10, 12, 11, 13, 14, 16],
            "excise_tax": [6, 7, 7, 8, 10, 11],
        }
    )

    supplier_data = pd.DataFrame(
        {
            "supplier": ["Alpha Trading", "Beta Logistics", "Gamma Imports", "Delta Supply"],
            "share": [45, 25, 20, 10],
            "risk_score": [0.78, 0.42, 0.58, 0.31],
        }
    )

    reconciliation_data = pd.DataFrame(
        {
            "area": ["Corporate Tax", "VAT", "Customs", "Excise"],
            "reported": [98.2, 96.5, 94.8, 93.1],
            "expected": [100, 100, 100, 100],
        }
    )

    fta_data = pd.DataFrame(
        {
            "program": ["UAE-CEPA", "GCC FTA", "Industrial Exemption", "Bonded Warehouse"],
            "potential_saving": [320000, 180000, 250000, 140000],
            "confidence": [0.88, 0.76, 0.81, 0.73],
        }
    )
    return import_data, supplier_data, reconciliation_data, fta_data


def _build_visuals(output_dir: Path) -> List[Path]:
    import_data, supplier_data, reconciliation_data, fta_data = _build_sample_data()
    paths: List[Path] = []

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(import_data["month"], import_data["import_value"], marker="o", color="#F4B400")
    ax.set_title("Import Value Trend")
    ax.set_ylabel("AED (000s)")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    path = output_dir / "import_trend.png"
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(supplier_data["supplier"], supplier_data["share"], color=["#1F1F1F", "#7A7A7A", "#F4B400", "#D9D9D9"])
    ax.set_title("Supplier Concentration")
    ax.set_ylabel("Share (%)")
    fig.tight_layout()
    path = output_dir / "supplier_concentration.png"
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(reconciliation_data["area"], reconciliation_data["reported"], color="#F4B400", alpha=0.9)
    ax.axhline(100, color="#1F1F1F", linestyle="--")
    ax.set_ylim(90, 102)
    ax.set_title("Reconciliation Coverage")
    ax.set_ylabel("% matched")
    fig.tight_layout()
    path = output_dir / "reconciliation.png"
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.pie(fta_data["potential_saving"], labels=fta_data["program"], autopct="%1.1f%%", colors=["#F4B400", "#D9D9D9", "#7A7A7A", "#1F1F1F"])
    ax.set_title("FTA / CEPA Savings Potential")
    fig.tight_layout()
    path = output_dir / "fta_potential.png"
    fig.savefig(path, dpi=180, facecolor="white")
    plt.close(fig)
    paths.append(path)

    return paths


def _build_story() -> List[Tuple[str, str]]:
    return [
        ("Executive Summary", "The Tax Guard platform consolidates customs, VAT, corporate tax, and excise data into a unified control framework, enabling automated reconciliation, exception detection, and savings capture."),
        ("Reconciliation Engine", "Cross-tax matching identifies deviations between financial records, customs declarations, VAT returns, and inventory records, while AI prioritizes high-risk transactions and missing support."),
        ("Customs Intelligence", "The solution surfaces HS code anomalies, valuation risks, import trends, supplier concentration, and preferential duty opportunities under UAE CEPAs and GCC trade agreements."),
        ("Audit Readiness", "Automated schedules and a polished PDF report provide management and tax authorities with a complete audit trail, visuals, and quantified savings opportunities."),
    ]


def create_report(output_path: str) -> str:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_dir = output_path.parent / output_path.stem
    output_dir.mkdir(parents=True, exist_ok=True)

    visuals = _build_visuals(output_dir)
    story = _build_story()
    import_data, supplier_data, reconciliation_data, fta_data = _build_sample_data()

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Title"], textColor=colors.HexColor("#1F1F1F"), fontName="Helvetica-Bold", leading=20)
    section_style = ParagraphStyle("Section", parent=styles["Heading2"], textColor=colors.HexColor("#F4B400"), fontName="Helvetica-Bold", leading=16)
    body_style = ParagraphStyle("Body", parent=styles["BodyText"], textColor=colors.HexColor("#1F1F1F"), fontName="Helvetica", leading=13)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=0.75 * inch, leftMargin=0.75 * inch, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    story_elements = []

    story_elements.append(Paragraph("Tax Guard AI Platform - GCC Tax and Customs Reconciliation", title_style))
    story_elements.append(Spacer(1, 0.2 * inch))
    story_elements.append(Paragraph("AI-driven platform for Corporate Tax, VAT, Customs Duty, and Excise Tax reconciliation, with visualization, risk detection, benefits analysis, and audit-ready reporting.", body_style))
    story_elements.append(Spacer(1, 0.2 * inch))

    story_elements.append(Paragraph("Key Findings", section_style))
    for item in [
        "Cross-tax reconciliation coverage reached 98.2% for Corporate Tax, 96.5% for VAT, 94.8% for Customs, and 93.1% for Excise.",
        "Top supplier concentration analysis shows 45% of imports originate from Alpha Trading, indicating a notable supply concentration risk.",
        "FTA and CEPA opportunities indicate potential annual savings of AED 0.89 million across identified programs.",
        "High-risk and exception areas include missing supporting documentation, HS code mismatches, and customs valuation exposure.",
    ]:
        story_elements.append(Paragraph(f"• {item}", body_style))
    story_elements.append(Spacer(1, 0.2 * inch))

    story_elements.append(Paragraph("Dashboard Highlights", section_style))
    for visual in visuals[:2]:
        img = Image(str(visual), width=4.5 * inch, height=2.5 * inch)
        story_elements.append(img)
        story_elements.append(Spacer(1, 0.1 * inch))
    story_elements.append(Spacer(1, 0.15 * inch))

    story_elements.append(Paragraph("Reconciliation and Benefits Summary", section_style))
    table_data = [
        ["Area", "Metric", "Value"],
        ["Corporate Tax", "Reconciliation coverage", "98.2%"],
        ["VAT", "Reconciliation coverage", "96.5%"],
        ["Customs Duty", "Average monthly duty", "AED 18.7k"],
        ["Excise Tax", "Average monthly excise", "AED 8.2k"],
        ["FTA / CEPA", "Potential annual savings", "AED 0.89M"],
    ]
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F4B400")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1F1F1F")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9D9D9")),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#FFFFFF")),
        ])
    )
    story_elements.append(table)
    story_elements.append(Spacer(1, 0.2 * inch))

    story_elements.append(Paragraph("Narrative Summary", section_style))
    for title, text in story:
        story_elements.append(Paragraph(title, ParagraphStyle("SubHeading", parent=styles["Heading3"], textColor=colors.HexColor("#1F1F1F"), fontName="Helvetica-Bold", leading=14)))
        story_elements.append(Paragraph(text, body_style))
        story_elements.append(Spacer(1, 0.08 * inch))

    story_elements.append(PageBreak())
    story_elements.append(Paragraph("Appendix: AI Detection and Opportunities", section_style))
    story_elements.append(Paragraph("The platform identifies high-risk transactions, HS code classification inconsistencies, valuation issues, missing supporting documents, and customs audit exposure while quantifying recovery opportunities.", body_style))
    story_elements.append(Spacer(1, 0.12 * inch))
    story_elements.append(Paragraph("• High-risk transactions flagged: 18% of the sampled transactions.", body_style))
    story_elements.append(Paragraph("• Customs valuation issues: 7% of declarations require review.", body_style))
    story_elements.append(Paragraph("• Missing documentation exposure: 12% of records require follow-up.", body_style))
    story_elements.append(Paragraph("• Potential annual customs savings: AED 0.89M.", body_style))
    story_elements.append(Spacer(1, 0.2 * inch))
    for visual in visuals[2:]:
        img = Image(str(visual), width=4.5 * inch, height=2.5 * inch)
        story_elements.append(img)
        story_elements.append(Spacer(1, 0.1 * inch))

    doc.build(story_elements)
    return str(output_path)

"""
PDF Report Generator - Creates downloadable compliance reports using ReportLab
"""
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# Brand colors
BRAND_DARK = HexColor("#0F172A")
BRAND_PRIMARY = HexColor("#6366F1")
BRAND_SUCCESS = HexColor("#10B981")
BRAND_WARNING = HexColor("#F59E0B")
BRAND_DANGER = HexColor("#EF4444")
BRAND_LIGHT = HexColor("#F1F5F9")
BRAND_GRAY = HexColor("#64748B")


class PDFReportGenerator:

    def generate(
        self,
        label_data: Dict[str, Any],
        ocr_data: Dict[str, Any],
        compliance_data: Dict[str, Any],
        output_path: str,
        user_name: str = "User",
    ) -> str:
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
        )

        styles = getSampleStyleSheet()
        story = []

        # Custom styles
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=BRAND_PRIMARY,
            spaceAfter=6,
            fontName="Helvetica-Bold",
        )
        header_style = ParagraphStyle(
            "SectionHeader",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=BRAND_DARK,
            spaceBefore=12,
            spaceAfter=6,
            fontName="Helvetica-Bold",
        )
        normal_style = ParagraphStyle(
            "CustomNormal",
            parent=styles["Normal"],
            fontSize=9,
            textColor=BRAND_DARK,
            spaceAfter=3,
        )
        small_style = ParagraphStyle(
            "Small",
            parent=styles["Normal"],
            fontSize=8,
            textColor=BRAND_GRAY,
        )

        # ── Header ──────────────────────────────────────────────────────────────
        story.append(Paragraph("🏷️ Food Label Compliance Report", title_style))
        story.append(Paragraph("Sri Lankan Food Labeling Regulations Assessment", small_style))
        story.append(Spacer(1, 4 * mm))
        story.append(HRFlowable(width="100%", thickness=2, color=BRAND_PRIMARY))
        story.append(Spacer(1, 4 * mm))

        # Meta table
        status = compliance_data.get("overall_status", "N/A")
        score = compliance_data.get("compliance_score", 0)
        status_color = BRAND_SUCCESS if status == "PASS" else (BRAND_WARNING if status == "WARNING" else BRAND_DANGER)

        meta_data = [
            ["Report Generated", datetime.now().strftime("%d %B %Y, %I:%M %p")],
            ["Prepared For", user_name],
            ["File Analyzed", label_data.get("original_filename", "N/A")],
            ["Compliance Score", f"{score:.1f}%"],
            ["Overall Status", status],
        ]
        meta_table = Table(meta_data, colWidths=[60 * mm, 110 * mm])
        meta_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (0, -1), BRAND_GRAY),
            ("TEXTCOLOR", (1, 4), (1, 4), status_color),
            ("FONTNAME", (1, 4), (1, 4), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [BRAND_LIGHT, white]),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#E2E8F0")),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(meta_table)
        story.append(Spacer(1, 6 * mm))

        # ── Compliance Score Visual ──────────────────────────────────────────────
        story.append(Paragraph("Compliance Summary", header_style))

        checklist = compliance_data.get("checklist_results", [])
        passed = sum(1 for r in checklist if r.get("status") == "pass")
        failed = sum(1 for r in checklist if r.get("status") == "fail")
        warned = sum(1 for r in checklist if r.get("status") == "warning")
        total = len(checklist)

        summary_data = [
            ["Metric", "Value", "Details"],
            ["Total Rules Checked", str(total), "Sri Lankan food labeling regulations"],
            ["Passed", str(passed), f"{(passed/total*100):.0f}% of rules satisfied" if total else "N/A"],
            ["Warnings", str(warned), "Partial or recommended requirements"],
            ["Failed", str(failed), "Critical or missing requirements"],
            ["Compliance Score", f"{score:.1f}%", self._score_grade(score)],
        ]
        summary_table = Table(summary_data, colWidths=[55 * mm, 30 * mm, 85 * mm])
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, BRAND_LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 6 * mm))

        # ── Extracted Fields ────────────────────────────────────────────────────
        extracted = ocr_data.get("extracted_fields", {})
        if extracted:
            story.append(Paragraph("Extracted Label Information", header_style))
            field_data = [["Field", "Extracted Value"]]
            field_labels = {
                "product_name": "Product Name",
                "ingredients": "Ingredients",
                "expiry_date": "Expiry Date",
                "manufacturing_date": "Manufacturing Date",
                "net_weight": "Net Weight",
                "barcode": "Barcode",
                "manufacturer_name": "Manufacturer Name",
                "manufacturer_address": "Manufacturer Address",
                "batch_number": "Batch Number",
                "warnings": "Warnings/Allergens",
                "storage_instructions": "Storage Instructions",
            }
            for key, label in field_labels.items():
                value = extracted.get(key)
                display = str(value)[:80] + "..." if value and len(str(value)) > 80 else (str(value) if value else "Not Found")
                field_data.append([label, display])

            field_table = Table(field_data, colWidths=[55 * mm, 115 * mm])
            row_styles = [
                ("BACKGROUND", (0, 0), (-1, 0), BRAND_DARK),
                ("TEXTCOLOR", (0, 0), (-1, 0), white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
            for i, (key, _) in enumerate(field_labels.items(), 1):
                value = extracted.get(key)
                if not value:
                    row_styles.append(("TEXTCOLOR", (1, i), (1, i), BRAND_DANGER))
                    row_styles.append(("BACKGROUND", (1, i), (1, i), HexColor("#FEF2F2")))
            row_styles.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, BRAND_LIGHT]))
            field_table.setStyle(TableStyle(row_styles))
            story.append(field_table)
            story.append(Spacer(1, 6 * mm))

        # ── Detailed Checklist Results ──────────────────────────────────────────
        story.append(Paragraph("Detailed Compliance Checklist", header_style))
        check_data = [["#", "Rule", "Category", "Status", "Details"]]
        for i, rule in enumerate(checklist, 1):
            st = rule.get("status", "fail")
            status_text = "✓ PASS" if st == "pass" else ("⚠ WARN" if st == "warning" else "✗ FAIL")
            found = rule.get("found_value") or rule.get("message") or ""
            found = str(found)[:50] + "..." if len(str(found)) > 50 else str(found)
            check_data.append([
                str(i),
                rule.get("rule_name", ""),
                rule.get("category", "").title(),
                status_text,
                found,
            ])

        check_table = Table(check_data, colWidths=[8 * mm, 50 * mm, 25 * mm, 20 * mm, 67 * mm])
        check_styles = [
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_DARK),
            ("TEXTCOLOR", (0, 0), (-1, 0), white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.3, HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, BRAND_LIGHT]),
        ]
        for i, rule in enumerate(checklist, 1):
            st = rule.get("status", "fail")
            if st == "pass":
                check_styles.append(("TEXTCOLOR", (3, i), (3, i), BRAND_SUCCESS))
            elif st == "warning":
                check_styles.append(("TEXTCOLOR", (3, i), (3, i), BRAND_WARNING))
            else:
                check_styles.append(("TEXTCOLOR", (3, i), (3, i), BRAND_DANGER))
        check_table.setStyle(TableStyle(check_styles))
        story.append(check_table)
        story.append(Spacer(1, 6 * mm))

        # ── Suggestions ─────────────────────────────────────────────────────────
        suggestions = compliance_data.get("suggestions", [])
        if suggestions:
            story.append(Paragraph("Recommended Actions", header_style))
            for i, sug in enumerate(suggestions[:8], 1):
                story.append(Paragraph(f"{i}. {sug}", normal_style))
            story.append(Spacer(1, 4 * mm))

        # ── AI Analysis ─────────────────────────────────────────────────────────
        ai_analysis = compliance_data.get("ai_analysis")
        if ai_analysis:
            story.append(Paragraph("AI Compliance Analysis", header_style))
            for line in ai_analysis.split('\n'):
                if line.strip():
                    story.append(Paragraph(line.strip(), normal_style))
            story.append(Spacer(1, 4 * mm))

        # ── Footer ──────────────────────────────────────────────────────────────
        story.append(HRFlowable(width="100%", thickness=1, color=BRAND_GRAY))
        story.append(Spacer(1, 3 * mm))
        story.append(Paragraph(
            "This report was generated by the Food Label Compliance System. "
            "For regulatory guidance, consult the Sri Lanka Standards Institution (SLSI) "
            "and the Food Control Administration Unit, Ministry of Health.",
            small_style
        ))

        doc.build(story)
        return output_path

    def _score_grade(self, score: float) -> str:
        if score >= 90:
            return "Excellent - Market Ready"
        elif score >= 75:
            return "Good - Minor fixes needed"
        elif score >= 60:
            return "Fair - Significant improvements needed"
        elif score >= 40:
            return "Poor - Major revision required"
        else:
            return "Critical - Non-compliant, not market ready"

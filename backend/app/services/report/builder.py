"""Assembles the PDF from its sections."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate

from . import sections_clinical, sections_patient, sections_results


def _footer(report_id: str):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(18 * mm, 10 * mm, f"{report_id} - Confidential medical information")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    return draw


def build_report(path: Path, app_name: str, record: dict, images: dict[str, Path]) -> None:
    """`record` is the stored prediction document, including the DB-sourced patient snapshot."""
    story = [
        *sections_patient.header(app_name, record),
        *sections_patient.patient(record),
        *sections_patient.xray(images),
        *sections_results.findings(record),
        *sections_results.gradcam(record, images),
        *sections_clinical.explanations(record),
        *sections_clinical.review(record),
        *sections_clinical.disclaimer(),
    ]
    footer = _footer(record["report_id"])
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm,
                      bottomMargin=18 * mm, title=record["report_id"]).build(
        story, onFirstPage=footer, onLaterPages=footer)

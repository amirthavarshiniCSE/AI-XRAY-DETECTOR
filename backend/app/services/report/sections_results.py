"""Findings, probabilities and Grad-CAM."""
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Table

from .elements import grid, image
from .theme import HEADING, PAGE_WIDTH, p


def findings(record: dict) -> list:
    found = record["predicted_findings"]
    flagged = {f["label"] for f in found}
    rows = [[p("Category"), p("Model probability"), p("Threshold"), p("Flagged")]]
    for score in sorted(record["prediction_scores"], key=lambda s: s["probability"], reverse=True):
        threshold = score.get("threshold")
        rows.append([p(score["label"]), p(f"{score['probability']:.1%}"),
                     p("-" if threshold is None else f"{threshold:.0%}"),
                     p("Yes" if score["label"] in flagged else "No")])
    summary = ", ".join(f["label"] for f in found) if found else "No category reached its detection threshold."
    w = PAGE_WIDTH
    return [p("AI-predicted findings", HEADING), p(summary), p("Prediction probabilities", HEADING),
            grid(rows, [w * 0.4, w * 0.25, w * 0.2, w * 0.15], header=True),
            p("Probabilities are model scores, not the clinical likelihood of disease.")]


def gradcam(record: dict, images: dict) -> list:
    half = PAGE_WIDTH / 2 - 3 * mm
    pictures = Table([[image(images["heatmap"], half, 75 * mm), image(images["overlay"], half, 75 * mm)],
                      [p("Heatmap"), p("Overlay")]], colWidths=[PAGE_WIDTH / 2] * 2)
    return [KeepTogether([p("Grad-CAM visualisation", HEADING), pictures, p(record["gradcam_text"])])]

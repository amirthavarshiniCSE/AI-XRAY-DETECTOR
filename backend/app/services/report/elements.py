"""Reusable PDF building blocks."""
from pathlib import Path

from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, Table, TableStyle

from .theme import LINE, PAGE_WIDTH, PALE, p


def image(path: Path, max_w: float, max_h: float) -> Image:
    w, h = ImageReader(str(path)).getSize()
    scale = min(max_w / w, max_h / h)
    return Image(str(path), width=w * scale, height=h * scale)


def grid(rows, widths, header=False) -> Table:
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP")]
    style.append(("BACKGROUND", (0, 0), (-1, 0) if header else (0, -1), PALE))
    table.setStyle(TableStyle(style))
    return table


def key_values(pairs) -> Table:
    return grid([[p(k), p(v)] for k, v in pairs], [42 * mm, PAGE_WIDTH - 42 * mm])

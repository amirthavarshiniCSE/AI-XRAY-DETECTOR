"""Colours and paragraph styles for the PDF."""
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph

BLUE = colors.HexColor("#0b4f8a")
PALE = colors.HexColor("#eaf3fb")
LINE = colors.HexColor("#c9d6e2")
PAGE_WIDTH = A4[0] - 36 * mm

_base = getSampleStyleSheet()
BODY = ParagraphStyle("b", parent=_base["BodyText"], fontSize=9.5, leading=13)
CENTER = ParagraphStyle("c", parent=BODY, alignment=1)
TITLE = ParagraphStyle("t", parent=_base["Title"], textColor=BLUE, fontSize=18, spaceAfter=2)
HEADING = ParagraphStyle("h", parent=_base["Heading2"], textColor=BLUE, fontSize=12, spaceBefore=10)


def p(text, style=BODY) -> Paragraph:
    return Paragraph(escape(str(text)), style)  # user text must never be parsed as markup

"""Explanations, follow-up, clinician review and disclaimer."""
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Spacer

from ..clinical.disclaimer import DISCLAIMER
from .elements import grid, key_values
from .theme import HEADING, PAGE_WIDTH, p

STATUS = {"confirmed": "Confirmed by reviewer", "rejected": "Rejected by reviewer",
          "needs_follow_up": "Needs follow-up"}


def explanations(record: dict) -> list:
    story = [p("Explanation of findings", HEADING)]
    story += [p(f"{e['label']}: {e['text']}") for e in record["explanations"]] or [p("No findings to explain.")]
    story.append(p("Recommended clinical follow-up", HEADING))
    return story + [p(f"- {item}") for item in record["follow_up"]]


def review(record: dict) -> list:
    data = record.get("review")
    if not data:
        return [p("Clinician review", HEADING), p("Not yet reviewed."), Spacer(1, 10 * mm),
                p("Reviewing clinician: ______________________    Date: ____________")]
    story = [p("Clinician review", HEADING), key_values([
        ("Assessment", STATUS[data["status"]]),
        ("Recorded by", data["reviewer_name"]),
        ("Recorded on", f"{data['reviewed_at']:%Y-%m-%d %H:%M} UTC"),
        ("Notes", data["notes"] or "None")])]
    if data["verdicts"]:
        rows = [[p("Category"), p("Reviewer verdict")]]
        rows += [[p(v["label"]), p(v["verdict"].title())] for v in data["verdicts"]]
        story += [Spacer(1, 3 * mm), grid(rows, [PAGE_WIDTH * 0.6, PAGE_WIDTH * 0.4], header=True)]
    return story


def disclaimer() -> list:
    return [KeepTogether([p("Medical disclaimer", HEADING), p(DISCLAIMER)])]

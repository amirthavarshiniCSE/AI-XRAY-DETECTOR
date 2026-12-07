"""Report header, patient details and the uploaded X-ray."""
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Spacer

from .elements import image, key_values
from .theme import CENTER, HEADING, PAGE_WIDTH, TITLE, p


def header(app_name: str, record: dict) -> list:
    return [
        p(app_name, TITLE),
        p("AI Chest X-ray Screening Report - NOT A CONFIRMED DIAGNOSIS", CENTER),
        Spacer(1, 4 * mm),
        key_values([("Report ID", record["report_id"]),
                    ("Generated", f"{record['created_at']:%Y-%m-%d %H:%M} UTC"),
                    ("Examination date", record["patient_snapshot"]["examination_date"]),
                    ("Model", f"{record['model_name']} (version {record['model_version']})")]),
    ]


def patient(record: dict) -> list:
    data = record["patient_snapshot"]
    return [p("Patient details", HEADING), key_values([
        ("Patient ID", data["patient_id"]), ("Name", data["name"]), ("Age", data["age"]),
        ("Gender", data["gender"].title() if data.get("gender") else "Not recorded"),
        ("Email", data.get("email") or "Not recorded")])]


def xray(images: dict) -> list:
    return [KeepTogether([p("Uploaded chest X-ray", HEADING), image(images["original"], PAGE_WIDTH, 90 * mm)])]

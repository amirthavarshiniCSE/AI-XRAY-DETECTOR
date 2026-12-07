"""Patient management."""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from ..core.responses import ApiError
from ..schemas.patient import PatientFields, PatientIn
from . import audit_service
from .context import Context

PUBLIC = ("patient_id", "name", "age", "gender", "email", "examination_date")


def public_patient(patient: dict) -> dict:
    return {k: patient.get(k) for k in PUBLIC}


def get_owned(ctx: Context, user: dict, patient_id: str) -> dict:
    patient = ctx.patients.get(user["_id"], patient_id)
    if patient is None:
        # Same answer for "does not exist" and "belongs to someone else".
        raise ApiError(404, "patient_not_found", "Patient not found.")
    return patient


def create(ctx: Context, user: dict, body: PatientIn) -> dict:
    doc = {**body.model_dump(mode="json"), "user_id": user["_id"], "created_at": datetime.now(timezone.utc)}
    try:
        ctx.patients.insert(doc)
    except DuplicateKeyError:
        raise ApiError(409, "patient_exists", "You already have a patient with this Patient ID.")
    audit_service.record(ctx, user["_id"], "patient.created", doc["patient_id"])
    return public_patient(doc)


def search(ctx: Context, user: dict, text: str, page: int, page_size: int) -> dict:
    items, total = ctx.patients.search(user["_id"], text.strip(), (page - 1) * page_size, page_size)
    return {"items": [public_patient(p) for p in items], "total": total, "page": page, "page_size": page_size}


def update(ctx: Context, user: dict, patient_id: str, body: PatientFields) -> dict:
    """Patient ID is immutable. Earlier reports keep the details recorded at analysis time."""
    patient = get_owned(ctx, user, patient_id)
    changes = body.model_dump(mode="json")
    ctx.patients.update(user["_id"], patient_id, changes)
    audit_service.record(ctx, user["_id"], "patient.updated", patient_id)
    return public_patient({**patient, **changes})


def delete(ctx: Context, user: dict, patient_id: str) -> None:
    """Deletes the patient together with all of their analyses, images and reports."""
    get_owned(ctx, user, patient_id)
    for report_id in ctx.predictions.report_ids_for_patient(user["_id"], patient_id):
        ctx.storage.delete_report(str(user["_id"]), report_id)
    ctx.predictions.delete_for_patient(user["_id"], patient_id)
    ctx.patients.delete(user["_id"], patient_id)
    audit_service.record(ctx, user["_id"], "patient.deleted", patient_id)

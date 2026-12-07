"""Patient records."""
from fastapi import APIRouter, Depends, Query

from ...core.responses import ok
from ...schemas.patient import PatientFields, PatientIn
from ...services import patient_service
from ..deps import Page, current_user, get_context, paging

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("", status_code=201)
def create(body: PatientIn, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(patient_service.create(ctx, user, body))


@router.get("")
def search(search: str = Query("", max_length=100), page: Page = Depends(paging),
           user=Depends(current_user), ctx=Depends(get_context)):
    return ok(patient_service.search(ctx, user, search, page.number, page.size))


@router.get("/{patient_id}")
def get(patient_id: str, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(patient_service.public_patient(patient_service.get_owned(ctx, user, patient_id)))


@router.put("/{patient_id}")
def update(patient_id: str, body: PatientFields, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(patient_service.update(ctx, user, patient_id, body))


@router.delete("/{patient_id}")
def delete(patient_id: str, user=Depends(current_user), ctx=Depends(get_context)):
    patient_service.delete(ctx, user, patient_id)
    return ok()

"""Upload and analyse; model status."""
from fastapi import APIRouter, Depends, File, Form, UploadFile

from ...core.responses import ok
from ...services import analysis_service
from ...services.upload_service import read_upload
from ..deps import current_user, get_context

router = APIRouter(tags=["analysis"])


@router.get("/model/status")
def model_status(user=Depends(current_user), ctx=Depends(get_context)):
    return ok(ctx.model.info())


@router.post("/predict", status_code=201)
def predict(patient_id: str = Form(...), file: UploadFile = File(...),
            user=Depends(current_user), ctx=Depends(get_context)):
    return ok(analysis_service.analyse(ctx, user, patient_id, read_upload(file, ctx.settings)))

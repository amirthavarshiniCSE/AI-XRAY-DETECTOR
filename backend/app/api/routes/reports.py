"""Results, private images, PDF and deletion."""
from typing import Literal

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from ...core.responses import ok
from ...services import report_service
from ..deps import current_user, get_context

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{report_id}")
def get(report_id: str, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(report_service.view(ctx, user, report_id))


@router.get("/{report_id}/images/{kind}")
def image(report_id: str, kind: Literal["original", "heatmap", "overlay"],
          user=Depends(current_user), ctx=Depends(get_context)):
    return FileResponse(report_service.image_path(ctx, user, report_id, kind), media_type="image/png")


@router.get("/{report_id}/download")
def download(report_id: str, user=Depends(current_user), ctx=Depends(get_context)):
    path = report_service.pdf_path(ctx, user, report_id)
    return FileResponse(path, media_type="application/pdf", filename=f"{report_id}.pdf")


@router.delete("/{report_id}")
def delete(report_id: str, user=Depends(current_user), ctx=Depends(get_context)):
    report_service.delete(ctx, user, report_id)
    return ok()

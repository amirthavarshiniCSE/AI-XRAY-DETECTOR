"""Per-category Grad-CAM."""
from typing import Literal

from fastapi import APIRouter, Depends
from fastapi import Path as PathParam
from fastapi.responses import FileResponse

from ...core.responses import ok
from ...schemas.review import HeatmapIn
from ...services import heatmap_service
from ..deps import current_user, get_context

router = APIRouter(prefix="/reports", tags=["heatmaps"])


@router.post("/{report_id}/heatmaps")
def create(report_id: str, body: HeatmapIn, user=Depends(current_user), ctx=Depends(get_context)):
    return ok(heatmap_service.create(ctx, user, report_id, body.label))


@router.get("/{report_id}/heatmaps/{index}/{kind}")
def image(report_id: str, kind: Literal["heatmap", "overlay"], index: int = PathParam(ge=0, le=999),
          user=Depends(current_user), ctx=Depends(get_context)):
    return FileResponse(heatmap_service.image_path(ctx, user, report_id, index, kind), media_type="image/png")

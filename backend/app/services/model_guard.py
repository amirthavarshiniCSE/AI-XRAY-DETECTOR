"""Runs model calls and converts their failures into API errors."""
import logging

from ml.inference import InferenceError
from ml.preprocessing import InvalidImage

from ..core.responses import ApiError

log = logging.getLogger("chestvision")


def require_model(model) -> None:
    if not model.ready:
        raise ApiError(503, "model_unavailable", model.status_message)


def run_model(call, *args):
    try:
        return call(*args)
    except InvalidImage as exc:
        raise ApiError(422, "invalid_image", str(exc))
    except InferenceError as exc:
        log.error("Inference configuration error: %s", exc)
        raise ApiError(500, "inference_failed", "The model could not analyse this image. Check the model configuration.")
    except Exception as exc:
        log.error("Inference failed: %s", type(exc).__name__)
        raise ApiError(500, "inference_failed", "The model could not analyse this image.")

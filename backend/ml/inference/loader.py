"""Loads the model once, or explains why it cannot."""
import logging
from pathlib import Path

from ..config import REQUIRED_FILES
from .service import ChestXrayModel
from .unavailable import UnavailableModel

log = logging.getLogger("chestvision")


def load_model_service(model_dir: Path):
    missing = [f for f in REQUIRED_FILES if not (model_dir / f).is_file()]
    if missing:
        return UnavailableModel(
            f"Trained model not installed. Add these files to the model folder and restart: {', '.join(missing)}"
        )
    try:
        return ChestXrayModel(model_dir)
    except Exception as exc:
        log.error("Model failed to load: %s", exc)  # configuration errors contain no patient data
        return UnavailableModel("The model files are present but could not be loaded. See the server log.")

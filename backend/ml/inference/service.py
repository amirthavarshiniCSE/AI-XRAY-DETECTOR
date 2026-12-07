"""The loaded model. Never trains and never invents results."""
import logging
import threading
from pathlib import Path

import numpy as np

from ..config import MODEL_FILE, ModelConfig, load_config
from ..explain.region import describe_region
from ..explain.render import render
from ..preprocessing import check_looks_like_radiograph, inspect_image, map_to_original, preprocess
from .postprocess import select_findings, to_probabilities
from .types import Analysis, Explanation, InferenceError

log = logging.getLogger("chestvision")


class ChestXrayModel:
    ready = True

    def __init__(self, model_dir: Path):
        import keras

        from ..explain.target_layer import find_target_layer

        self.config: ModelConfig = load_config(model_dir)
        self.model = keras.saving.load_model(model_dir / MODEL_FILE, compile=False)
        c = self.config
        expected = (*c.image_size, c.channels)
        input_shape = tuple(self.model.inputs[0].shape[1:])
        if len(input_shape) != 3 or any(a is not None and a != b for a, b in zip(input_shape, expected)):
            raise InferenceError(f"Model input {input_shape} does not match preprocessing config {expected}.")
        units = self.model.outputs[0].shape[-1]
        wanted = 1 if c.task_type == "binary" else len(c.labels)
        if len(self.model.outputs) != 1 or units != wanted:
            raise InferenceError(f"Model has {units} outputs but the configuration expects {wanted}.")
        self.gradcam_layer = find_target_layer(self.model, expected, c.gradcam_layer)
        self._lock = threading.Lock()  # Grad-CAM temporarily instruments the shared model
        self.status_message = f"{c.model_name} {c.model_version} loaded."

    def info(self) -> dict:
        c = self.config
        return {"ready": True, "message": self.status_message, "model_name": c.model_name,
                "model_version": c.model_version, "task_type": c.task_type, "labels": c.labels}

    def _run(self, data: bytes):
        rgb = inspect_image(data)
        check_looks_like_radiograph(rgb)
        batch, geometry = preprocess(data, rgb, self.config)
        raw = np.asarray(self.model(batch, training=False))[0].astype(np.float64)
        return rgb, batch, geometry, to_probabilities(raw, self.config)

    def analyze(self, data: bytes) -> Analysis:
        with self._lock:
            rgb, batch, geometry, probs = self._run(data)
            scores, findings, target = select_findings(probs, self.config)
            explanation = self._explain(rgb, batch, geometry, target["label"], target in findings)
        return Analysis(scores, findings, rgb, explanation.heatmap, explanation.overlay, explanation.gradcam)

    def explain(self, data: bytes, label: str) -> Explanation:
        """Heatmap for any one category. Does not change stored probabilities."""
        if label not in self.config.labels:
            raise KeyError(label)
        with self._lock:
            rgb, batch, geometry, probs = self._run(data)
            _, findings, _ = select_findings(probs, self.config)
            return self._explain(rgb, batch, geometry, label, any(f["label"] == label for f in findings))

    def _explain(self, rgb, batch, geometry, label: str, is_finding: bool) -> Explanation:
        cam, error = self._heatmap(batch, self.config.labels.index(label))
        heat = np.clip(map_to_original(cam, geometry, self.config.image_size), 0, 1)
        colored, overlay = render(rgb, heat)
        informative = bool(heat.max() > 0)
        return Explanation(colored, overlay, {
            "target_label": label,
            "target_is_finding": is_finding,
            "layer": self.gradcam_layer,
            "informative": informative,
            "region": describe_region(heat) if informative else None,
            "note": error,
        })

    def _heatmap(self, batch: np.ndarray, index: int):
        from ..explain.gradcam import compute_heatmap

        negate = False
        if self.config.task_type == "binary":
            index, negate = 0, index == 0
        try:
            return compute_heatmap(self.model, batch, index, self.gradcam_layer, negate), None
        except Exception as exc:  # a failed explanation must be visible, not faked
            log.error("Grad-CAM failed: %s", type(exc).__name__)
            return np.zeros((2, 2), np.float32), "Grad-CAM could not be computed for this model."

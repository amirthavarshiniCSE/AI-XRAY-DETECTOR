"""Small helpers for reading and checking exported JSON."""
import json
from pathlib import Path

from .schema import ModelConfigError


def _read(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ModelConfigError(f"{path.name} is not readable JSON: {exc}")


def _require(data: dict, key: str, source: str):
    if key not in data:
        raise ModelConfigError(f'{source} is missing "{key}".')
    return data[key]


def _choice(value, allowed: tuple, name: str):
    if value not in allowed:
        raise ModelConfigError(f"{name} must be one of {', '.join(allowed)}; got {value!r}.")
    return value


def _parse_labels(raw) -> list[str]:
    if isinstance(raw, dict) and "labels" in raw:
        raw = raw["labels"]
    if isinstance(raw, dict):  # {"0": "Atelectasis", "1": ...}
        try:
            keys = sorted(raw, key=int)
        except ValueError:
            raise ModelConfigError("class_labels.json: object keys must be output indices (0, 1, ...).")
        if [int(k) for k in keys] != list(range(len(keys))):
            raise ModelConfigError("class_labels.json: indices must be 0..N-1 without gaps.")
        raw = [raw[k] for k in keys]
    if not isinstance(raw, list) or not raw or not all(isinstance(x, str) and x for x in raw):
        raise ModelConfigError("class_labels.json must be a non-empty list of label names in model output order.")
    if len(set(raw)) != len(raw):
        raise ModelConfigError("class_labels.json contains duplicate labels.")
    return raw

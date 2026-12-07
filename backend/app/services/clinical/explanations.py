"""Explanations and follow-up for predicted findings."""
from .knowledge import _ALIASES, _FINDINGS, _GENERIC


def describe(label: str) -> tuple[str, str]:
    key = "".join(ch for ch in label.lower() if ch.isalnum())
    return _FINDINGS.get(_ALIASES.get(key, key), _GENERIC)


def build_explanations(findings: list[dict]) -> tuple[list[dict], list[str]]:
    explanations = [{"label": f["label"], "text": describe(f["label"])[0]} for f in findings]
    if findings:
        follow_up = [f"{f['label']}: {describe(f['label'])[1]}" for f in findings]
    else:
        follow_up = ["No category reached its detection threshold. This does not rule out disease; "
                     "the image should still be reviewed by a qualified professional, "
                     "especially if the patient has symptoms."]
    return explanations, follow_up

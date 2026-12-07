"""Clinician review and on-demand heatmap requests."""
from typing import Literal

from pydantic import Field, field_validator

from .common import Strict

ReviewStatus = Literal["confirmed", "rejected", "needs_follow_up"]


class FindingVerdict(Strict):
    label: str = Field(min_length=1, max_length=100)
    verdict: Literal["agree", "disagree", "uncertain"]


class ReviewIn(Strict):
    status: ReviewStatus
    verdicts: list[FindingVerdict] = Field(default_factory=list, max_length=100)
    notes: str = Field(default="", max_length=2000)

    @field_validator("notes")
    @classmethod
    def trim(cls, v: str) -> str:
        return v.strip()


class HeatmapIn(Strict):
    label: str = Field(min_length=1, max_length=100)

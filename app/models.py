from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Verdict(str, Enum):
    PASS = "PASS"
    FIX = "FIX"
    BLOCK = "BLOCK"


class WordCountBounds(BaseModel):
    model_config = ConfigDict(extra="ignore")

    min: int | None = None
    max: int | None = None


class Brief(BaseModel):
    """Campaign brief rules applied to asset copy."""

    model_config = ConfigDict(extra="ignore")

    name: str = "untitled"
    word_count: WordCountBounds | None = None
    mandatory_keywords: list[str] = Field(default_factory=list)
    forbidden_words: list[str] = Field(default_factory=list)
    forbidden_claims: list[str] = Field(default_factory=list)
    required_disclaimers: list[str] = Field(default_factory=list)
    max_personal_attribute_questions: int | None = None

    @field_validator(
        "mandatory_keywords",
        "forbidden_words",
        "forbidden_claims",
        "required_disclaimers",
        mode="before",
    )
    @classmethod
    def _string_list(cls, value: Any) -> list[str]:
        if not isinstance(value, list):
            return []
        return [item for item in value if isinstance(item, str) and item != ""]


class Finding(BaseModel):
    rule_id: str
    message: str
    penalty: int
    critical: bool = False
    line: int | None = None
    snippet: str | None = None


class EvaluationReport(BaseModel):
    brief: str
    score: int
    verdict: Verdict
    has_critical: bool
    word_count: int
    findings: list[Finding]


class EvaluateRequest(BaseModel):
    brief: Brief | None = None
    asset_text: str | None = None
    brief_path: str | None = None
    asset_path: str | None = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    python: str


class ErrorResponse(BaseModel):
    error: str
    message: str

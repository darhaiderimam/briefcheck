from __future__ import annotations

import re
from typing import Protocol

from app.models import Brief, Finding


class AssetContext:
    """Normalized asset text helpers shared by rules."""

    def __init__(self, asset_text: str) -> None:
        normalized_newlines = asset_text.replace("\r\n", "\n").replace("\r", "\n")
        self.lines: list[str] = [] if normalized_newlines == "" else normalized_newlines.split("\n")

        trimmed = asset_text.strip()
        if trimmed == "":
            self.word_count = 0
        else:
            self.word_count = len(re.split(r"\s+", trimmed))

        self.normalized = asset_text.lower()

    def find_line_containing(self, needle: str, *, case_insensitive: bool = True) -> int | None:
        needle_norm = needle.lower() if case_insensitive else needle
        for index, line in enumerate(self.lines):
            haystack = line.lower() if case_insensitive else line
            if needle_norm in haystack:
                return index + 1
        return None

    def contains(self, needle: str, *, case_insensitive: bool = True) -> bool:
        if case_insensitive:
            return needle.lower() in self.normalized
        return needle in "\n".join(self.lines)


class Rule(Protocol):
    def id(self) -> str: ...

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]: ...

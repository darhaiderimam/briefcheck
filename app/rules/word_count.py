from __future__ import annotations

from app.models import Brief, Finding
from app.rules.base import AssetContext


class WordCountRule:
    def id(self) -> str:
        return "word_count"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        if brief.word_count is None:
            return []

        findings: list[Finding] = []
        count = context.word_count
        minimum = brief.word_count.min
        maximum = brief.word_count.max

        if minimum is not None and count < minimum:
            deficit = minimum - count
            penalty = min(40, 10 + (deficit * 2))
            findings.append(
                Finding(
                    rule_id=self.id(),
                    message=f"Word count {count} is below minimum {minimum}.",
                    penalty=penalty,
                    critical=False,
                    line=1,
                    snippet=self._snippet(context),
                )
            )

        if maximum is not None and count > maximum:
            excess = count - maximum
            penalty = min(40, 10 + (excess * 2))
            findings.append(
                Finding(
                    rule_id=self.id(),
                    message=f"Word count {count} exceeds maximum {maximum}.",
                    penalty=penalty,
                    critical=False,
                    line=1,
                    snippet=self._snippet(context),
                )
            )

        return findings

    def _snippet(self, context: AssetContext) -> str:
        if not context.lines:
            return ""
        return context.lines[0][:80]

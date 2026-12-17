from __future__ import annotations

from app.models import Brief, Finding
from app.rules.base import AssetContext


class ForbiddenWordsRule:
    def id(self) -> str:
        return "forbidden_words"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        findings: list[Finding] = []
        for word in brief.forbidden_words:
            line = context.find_line_containing(word)
            if line is not None:
                snippet = context.lines[line - 1] if line - 1 < len(context.lines) else ""
                findings.append(
                    Finding(
                        rule_id=self.id(),
                        message=f'Forbidden word present: "{word}".',
                        penalty=20,
                        critical=True,
                        line=line,
                        snippet=snippet.strip()[:120],
                    )
                )
        return findings

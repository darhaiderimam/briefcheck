from __future__ import annotations

from app.models import Brief, Finding
from app.rules.base import AssetContext


class ForbiddenClaimsRule:
    def id(self) -> str:
        return "forbidden_claims"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        findings: list[Finding] = []
        for claim in brief.forbidden_claims:
            line = context.find_line_containing(claim)
            if line is not None:
                snippet = context.lines[line - 1] if line - 1 < len(context.lines) else ""
                findings.append(
                    Finding(
                        rule_id=self.id(),
                        message=f'Forbidden claim present: "{claim}".',
                        penalty=25,
                        critical=True,
                        line=line,
                        snippet=snippet.strip()[:120],
                    )
                )
        return findings

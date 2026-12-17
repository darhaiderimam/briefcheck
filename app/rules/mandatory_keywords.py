from __future__ import annotations

from app.models import Brief, Finding
from app.rules.base import AssetContext


class MandatoryKeywordsRule:
    def id(self) -> str:
        return "mandatory_keywords"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        findings: list[Finding] = []
        for keyword in brief.mandatory_keywords:
            if not context.contains(keyword):
                findings.append(
                    Finding(
                        rule_id=self.id(),
                        message=f'Missing mandatory keyword: "{keyword}".',
                        penalty=15,
                        critical=False,
                        line=None,
                        snippet=None,
                    )
                )
        return findings

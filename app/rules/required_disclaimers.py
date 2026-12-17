from __future__ import annotations

from app.models import Brief, Finding
from app.rules.base import AssetContext


class RequiredDisclaimersRule:
    def id(self) -> str:
        return "required_disclaimers"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        findings: list[Finding] = []
        for disclaimer in brief.required_disclaimers:
            if not context.contains(disclaimer):
                findings.append(
                    Finding(
                        rule_id=self.id(),
                        message=f'Missing required disclaimer: "{disclaimer}".',
                        penalty=20,
                        critical=True,
                        line=None,
                        snippet=None,
                    )
                )
        return findings

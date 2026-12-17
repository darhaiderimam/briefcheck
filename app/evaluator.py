from __future__ import annotations

from app.models import Brief, EvaluationReport, Finding, Verdict
from app.rules import DEFAULT_RULES, AssetContext, Rule


class Evaluator:
    def __init__(self, rules: list[Rule] | None = None) -> None:
        self.rules = rules if rules is not None else list(DEFAULT_RULES)

    def evaluate(self, brief: Brief, asset_text: str) -> EvaluationReport:
        context = AssetContext(asset_text)
        findings: list[Finding] = []

        for rule in self.rules:
            findings.extend(rule.evaluate(brief, asset_text, context))

        total_penalty = sum(finding.penalty for finding in findings)
        has_critical = any(finding.critical for finding in findings)
        score = max(0, 100 - total_penalty)
        verdict = self._verdict(score, has_critical)

        return EvaluationReport(
            brief=brief.name,
            score=score,
            verdict=verdict,
            has_critical=has_critical,
            word_count=context.word_count,
            findings=findings,
        )

    def _verdict(self, score: int, has_critical: bool) -> Verdict:
        if has_critical or score < 60:
            return Verdict.BLOCK
        if score >= 85:
            return Verdict.PASS
        return Verdict.FIX

from __future__ import annotations

import re

from app.models import Brief, Finding
from app.rules.base import AssetContext

# Meta-style personal attribute questions ("Are you…", "Do you have…").
_PATTERN = re.compile(
    r"\b(?:are you|do you|have you|is your|does your)\b[^.!?\n]{0,80}\?",
    re.IGNORECASE | re.UNICODE,
)


class PersonalAttributeQuestionsRule:
    def id(self) -> str:
        return "max_personal_attribute_questions"

    def evaluate(self, brief: Brief, asset_text: str, context: AssetContext) -> list[Finding]:
        if brief.max_personal_attribute_questions is None:
            return []

        matches: list[dict[str, object]] = []
        for index, line in enumerate(context.lines):
            for match in _PATTERN.finditer(line):
                matches.append(
                    {
                        "line": index + 1,
                        "snippet": match.group(0).strip()[:120],
                    }
                )

        count = len(matches)
        maximum = brief.max_personal_attribute_questions
        if count <= maximum:
            return []

        excess = count - maximum
        penalty_per = 10
        critical = excess >= 2
        findings: list[Finding] = []

        for i, match in enumerate(matches[maximum:]):
            findings.append(
                Finding(
                    rule_id=self.id(),
                    message=(
                        f"Personal attribute question exceeds limit of {maximum} "
                        f"(found {count})."
                    ),
                    penalty=min(40, penalty_per * excess) if i == 0 else 0,
                    critical=critical and i == 0,
                    line=int(match["line"]),
                    snippet=str(match["snippet"]),
                )
            )

        return findings

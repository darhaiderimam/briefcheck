from __future__ import annotations

from app.rules.base import AssetContext, Rule
from app.rules.forbidden_claims import ForbiddenClaimsRule
from app.rules.forbidden_words import ForbiddenWordsRule
from app.rules.mandatory_keywords import MandatoryKeywordsRule
from app.rules.personal_attribute_questions import PersonalAttributeQuestionsRule
from app.rules.required_disclaimers import RequiredDisclaimersRule
from app.rules.word_count import WordCountRule

DEFAULT_RULES: list[Rule] = [
    WordCountRule(),
    MandatoryKeywordsRule(),
    ForbiddenWordsRule(),
    ForbiddenClaimsRule(),
    RequiredDisclaimersRule(),
    PersonalAttributeQuestionsRule(),
]

__all__ = [
    "AssetContext",
    "DEFAULT_RULES",
    "ForbiddenClaimsRule",
    "ForbiddenWordsRule",
    "MandatoryKeywordsRule",
    "PersonalAttributeQuestionsRule",
    "RequiredDisclaimersRule",
    "Rule",
    "WordCountRule",
]

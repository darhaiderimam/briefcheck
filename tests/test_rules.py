from app.models import Brief, WordCountBounds
from app.rules.base import AssetContext
from app.rules.mandatory_keywords import MandatoryKeywordsRule
from app.rules.personal_attribute_questions import PersonalAttributeQuestionsRule
from app.rules.word_count import WordCountRule


def test_word_count_below_and_above() -> None:
    rule = WordCountRule()
    brief = Brief(name="wc", word_count=WordCountBounds(min=5, max=8))
    context = AssetContext("one two three")

    findings = rule.evaluate(brief, "one two three", context)

    assert len(findings) == 1
    assert "below minimum" in findings[0].message

    long_text = "one two three four five six seven eight nine ten"
    findings_max = rule.evaluate(brief, long_text, AssetContext(long_text))
    assert len(findings_max) == 1
    assert "exceeds maximum" in findings_max[0].message


def test_mandatory_keywords_case_insensitive() -> None:
    rule = MandatoryKeywordsRule()
    brief = Brief(name="kw", mandatory_keywords=["BriefCheck", "UTM"])
    text = "ship with briefcheck and utm tags"
    findings = rule.evaluate(brief, text, AssetContext(text))

    assert findings == []


def test_personal_attribute_questions_respect_limit() -> None:
    rule = PersonalAttributeQuestionsRule()
    brief = Brief(name="pa", max_personal_attribute_questions=1)
    text = "Are you a parent?\nReady for spring?\nDo you struggle with sleep?"
    findings = rule.evaluate(brief, text, AssetContext(text))

    assert findings
    # First question is within limit; excess is the second match on line 3.
    assert findings[0].line == 3


def test_asset_context_word_count_empty() -> None:
    context = AssetContext("  \n\t  ")
    assert context.word_count == 0

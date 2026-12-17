from app.evaluator import Evaluator
from app.models import Brief, Verdict
from tests.conftest import load_json, load_text


def test_pass_asset_clears_brief() -> None:
    evaluator = Evaluator()
    brief = Brief.model_validate(load_json("briefs/pass-brief.json"))
    asset = load_text("assets/pass-ad.txt")

    result = evaluator.evaluate(brief, asset)

    assert result.verdict == Verdict.PASS
    assert result.score >= 85
    assert result.has_critical is False
    assert result.findings == []


def test_block_on_forbidden_and_personal_questions() -> None:
    evaluator = Evaluator()
    brief = Brief.model_validate(load_json("briefs/strict-policy-brief.json"))
    asset = load_text("assets/block-ad.txt")

    result = evaluator.evaluate(brief, asset)

    assert result.verdict == Verdict.BLOCK
    assert result.has_critical is True
    assert result.score < 60

    rule_ids = [finding.rule_id for finding in result.findings]
    assert "forbidden_words" in rule_ids
    assert "max_personal_attribute_questions" in rule_ids


def test_fix_when_score_in_middle_band() -> None:
    # Two missing keywords → −30 → score 70 → FIX (no critical rules).
    evaluator = Evaluator()
    brief = Brief(
        name="fix-band",
        mandatory_keywords=["BriefCheck", "attribution", "pipeline"],
    )
    asset = "BriefCheck helps teams ship clearer campaign assets before spend."

    result = evaluator.evaluate(brief, asset)

    assert result.verdict == Verdict.FIX
    assert result.score == 70
    assert result.has_critical is False


def test_critical_forces_block_even_with_high_score() -> None:
    evaluator = Evaluator()
    brief = Brief(name="critical-only", forbidden_words=["guaranteed"])
    asset = "Our plan is guaranteed to work for every brand."

    result = evaluator.evaluate(brief, asset)

    assert result.verdict == Verdict.BLOCK
    assert result.has_critical is True
    assert result.score == 80


def test_findings_include_line_and_penalty() -> None:
    evaluator = Evaluator()
    brief = Brief(
        name="lines",
        forbidden_claims=["cure all"],
        required_disclaimers=["Results may vary"],
        max_personal_attribute_questions=0,
    )
    asset = "Line one is fine.\nWe can cure all issues today.\nAre you over 40?"

    result = evaluator.evaluate(brief, asset)

    assert result.findings
    claim = next(f for f in result.findings if f.rule_id == "forbidden_claims")
    assert claim.line == 2
    assert claim.penalty > 0
    assert claim.critical is True
    assert claim.snippet is not None


def test_report_shape() -> None:
    evaluator = Evaluator()
    brief = Brief.model_validate({"name": "shape", "mandatory_keywords": ["BriefCheck"]})
    result = evaluator.evaluate(brief, "Hello BriefCheck world")
    data = result.model_dump()

    assert "score" in data
    assert "verdict" in data
    assert "findings" in data
    assert "has_critical" in data
    assert "word_count" in data
    assert data["brief"] == "shape"

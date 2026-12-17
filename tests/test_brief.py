from app.models import Brief


def test_from_dict_defaults() -> None:
    brief = Brief.model_validate({})

    assert brief.name == "untitled"
    assert brief.word_count is None
    assert brief.mandatory_keywords == []
    assert brief.max_personal_attribute_questions is None


def test_from_dict_parses_all_fields() -> None:
    brief = Brief.model_validate(
        {
            "name": "demo",
            "word_count": {"min": 10, "max": 50},
            "mandatory_keywords": ["a", "", 12, "b"],
            "forbidden_words": ["x"],
            "forbidden_claims": ["y"],
            "required_disclaimers": ["z"],
            "max_personal_attribute_questions": 2,
        }
    )

    assert brief.name == "demo"
    assert brief.word_count is not None
    assert brief.word_count.min == 10
    assert brief.word_count.max == 50
    assert brief.mandatory_keywords == ["a", "b"]
    assert brief.forbidden_words == ["x"]
    assert brief.forbidden_claims == ["y"]
    assert brief.required_disclaimers == ["z"]
    assert brief.max_personal_attribute_questions == 2

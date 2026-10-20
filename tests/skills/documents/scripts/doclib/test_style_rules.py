import pytest

from doclib.paths import BANNED_WORDS
from doclib.style_rules import Rule, find, load_rules, word_count


@pytest.fixture(scope="module")
def rules() -> list[Rule]:
    return load_rules(BANNED_WORDS)


def test_rules_come_from_the_writing_style_skill(rules: list[Rule]) -> None:
    labels = {rule.label for rule in rules}
    assert {"delve", "utilize", "moreover", "poised to"} <= labels
    assert "comprehensive" not in labels


def test_unconditional_words_are_errors_and_conditional_ones_warnings(rules: list[Rule]) -> None:
    hits = find("We utilize the data. Thus the model works. We leveraged it.", rules)
    assert (True, next(m for e, m in hits if "utilize" in m)) in hits
    assert all(
        not error for error, message in hits if "'thus'" in message or "'leverage'" in message
    )


def test_filler_phrases_and_inflections_are_found(rules: list[Rule]) -> None:
    messages = [m for _, m in find("It’s important to note that we facilitated it.", rules)]
    assert any("important to note" in m for m in messages)
    assert any("facilitate" in m for m in messages)


def test_a_hit_inside_a_longer_hit_counts_once(rules: list[Rule]) -> None:
    assert len(find("We delve into it.", rules)) == 1


def test_dashes(rules: list[Rule]) -> None:
    assert any("em dash" in m for _, m in find("fast — and cheap", rules))
    assert any("en dash" in m for _, m in find("fast – and cheap", rules))
    assert find("k = 1–20 for EN–FR", rules, ("range-dash",)) == []
    assert find("k = 1–20", rules) != []
    assert find("fast – and cheap", rules, ("range-dash",)) != []


def test_word_count() -> None:
    assert word_count("The score is 0.751, at AL 2.6 words.") == 8

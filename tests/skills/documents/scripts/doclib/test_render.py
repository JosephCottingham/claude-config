import pytest

from doclib.render import RenderError, placeholders, render

FACTS = {
    "score": {"text": "0.751", "source": "r.json"},
    "p1.gap": {"text": "+0.071", "source": "r.json"},
}


def test_render_fills_each_placeholder() -> None:
    assert render("COMET {{fact:score}}, gap {{fact:p1.gap}}", FACTS) == "COMET 0.751, gap +0.071"


def test_render_fails_on_an_unknown_key() -> None:
    with pytest.raises(RenderError, match="nope"):
        render("{{fact:nope}}", FACTS, "src/main.md")


def test_render_leaves_latex_and_bibtex_braces_alone() -> None:
    text = r"\textbf{{\small x}} @article{k, title = {{NLLB}}}"
    assert render(text, FACTS) == text
    assert placeholders(text) == []

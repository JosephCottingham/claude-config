from pathlib import Path

import pytest
from pptx import Presentation

from doclib.manifest import load_manifest
from doclib.slides import DeckError, build_deck, describe_layouts, digest, template_path
from doclib.workspace import prepare

DOC = "docs/documents/sample"
TEMPLATE = "aws-summit-speaker-template.pptx"


def build(repo: Path, deck_yaml: str | None = None) -> Path:
    doc = repo / DOC
    if deck_yaml is not None:
        (doc / "src/deck.yaml").write_text(deck_yaml)
    manifest = load_manifest(doc)
    target = manifest.targets["deck"]
    return build_deck(
        manifest,
        target,
        prepare(
            manifest,
            target,
            {
                "score": {"text": "0.751", "source": "r"},
                "latency": {"text": "320 ms", "source": "r"},
            },
        ),
    )[0]


def test_the_deck_has_only_the_planned_slides(built: Path) -> None:
    prs = Presentation(str(built / DOC / "out/deck.pptx"))
    assert [s.slide_layout.name for s in prs.slides] == [
        "1_Section divider",
        "Title and Bulleted Content",
        "Title and image",
        "Title only",
    ]


def test_unfilled_placeholders_are_removed_and_notes_are_set(built: Path) -> None:
    slide = Presentation(str(built / DOC / "out/deck.pptx")).slides[1]
    assert {ph.placeholder_format.idx for ph in slide.placeholders} == {0, 12}
    assert slide.notes_slide.notes_text_frame.text == "The score comes from results.json."
    body = next(ph for ph in slide.placeholders if ph.placeholder_format.idx == 12)
    assert [(p.level, p.text) for p in body.text_frame.paragraphs] == [
        (0, "Score 0.751"),
        (1, "at 320 ms"),
        (0, "One more point"),
    ]


def test_a_figure_is_fitted_without_a_crop(built: Path) -> None:
    slide = Presentation(str(built / DOC / "out/deck.pptx")).slides[2]
    picture = next(s for s in slide.shapes if s.shape_type == 14 or hasattr(s, "image"))
    assert (picture.crop_left, picture.crop_right, picture.crop_top, picture.crop_bottom) == (
        0,
        0,
        0,
        0,
    )
    assert abs(picture.width / picture.height - 400 / 240) < 0.01


def test_the_table_holds_the_rendered_facts(built: Path) -> None:
    slide = Presentation(str(built / DOC / "out/deck.pptx")).slides[3]
    table = next(s for s in slide.shapes if s.has_table).table
    assert [c.text for c in table.rows[1].cells] == ["Score", "0.751"]


def test_the_template_does_not_change(repo: Path) -> None:
    before = digest(template_path(TEMPLATE))
    build(repo)
    assert digest(template_path(TEMPLATE)) == before


@pytest.mark.parametrize(
    ("deck", "message"),
    [
        ('slides:\n  - layout: "No such layout"\n    fill: {0: x}\n', "is not in"),
        ('slides:\n  - layout: "Title only"\n    fill: {0: x, 99: y}\n', "not in layout"),
        ('slides:\n  - layout: "1_Blank"\n', "fallback_reason"),
        ('slides:\n  - layout: "Title only"\n    fill: {0: ""}\n', "is empty"),
        ('slides:\n  - layout: "Title only"\n    fill: {0: "Click to add text"}\n', "leftover"),
        (
            'slides:\n  - layout: "Title and image"\n'
            "    fill: {0: x, 12: {image: assets/figures/nope.png}}\n",
            "does not exist",
        ),
    ],
)
def test_rule_violations_fail(repo: Path, deck: str, message: str) -> None:
    with pytest.raises(DeckError, match=message):
        build(repo, deck)


def test_describe_layouts_lists_placeholder_indices() -> None:
    lines = describe_layouts(template_path(TEMPLATE))
    assert "'Title and Bulleted Content'" in lines
    assert any(line.strip().startswith("idx 12 BODY") for line in lines)

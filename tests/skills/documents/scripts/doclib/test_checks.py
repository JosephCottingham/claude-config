from pathlib import Path

import pytest

from doclib.checks import (
    Issue,
    body_end_page,
    check_citations,
    check_images,
    check_provenance,
    check_target,
    check_uses,
    latex_prose,
)
from doclib.manifest import load_manifest
from doclib.workspace import prepare

DOC = "docs/documents/sample"
FACTS = {"score": {"text": "0.751", "source": "r"}, "latency": {"text": "320 ms", "source": "r"}}


def errors(issues: list[Issue]) -> list[str]:
    return [i.message for i in issues if i.level == "error"]


def test_a_moved_uses_asset_fails(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(repo)
    (repo / "docs/assets/figures/shared.png").rename(repo / "docs/assets/figures/moved.png")
    assert errors(check_uses(load_manifest(Path(DOC)))) == [
        "docs/assets/figures/shared.png does not exist"
    ]


def test_provenance_needs_an_entry_for_each_file_and_a_file_for_each_entry(repo: Path) -> None:
    assets = repo / DOC / "assets"
    assert check_provenance(assets) == []
    (assets / "screenshots/extra.png").write_bytes(b"x")
    (assets / "SOURCES.yaml").write_text(
        (assets / "SOURCES.yaml").read_text()
        + "- file: external/logo.svg\n  source: x\n  captured: 2026-10-20\n"
    )
    messages = errors(check_provenance(assets))
    assert "no SOURCES.yaml entry" in messages
    assert "entry external/logo.svg has no file" in messages


def test_a_missing_image_fails(repo: Path) -> None:
    doc = repo / DOC
    (doc / "src/report.md").write_text("![x](assets/figures/nope.png)\n")
    manifest = load_manifest(doc)
    target = manifest.targets["report"]
    assert errors(check_images(target, prepare(manifest, target, FACTS))) == [
        "image assets/figures/nope.png does not exist"
    ]


def test_an_unknown_citation_fails(repo: Path) -> None:
    doc = repo / DOC
    tex = doc / "src/paper/main.tex"
    tex.write_text(tex.read_text().replace(r"\citep{known2020}", r"\citep{known2020,ghost2021}"))
    manifest = load_manifest(doc)
    target = manifest.targets["paper"]
    assert errors(check_citations(target, prepare(manifest, target, FACTS))) == [
        "citation ghost2021 is not in any .bib file"
    ]


def target_issues(root: Path, name: str, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    monkeypatch.chdir(root)
    manifest = load_manifest(Path(DOC))
    target = manifest.targets[name]
    build = prepare(manifest, target, FACTS)
    outputs = [manifest.out_dir / f"{name}.{fmt}" for fmt in target.outputs]
    return errors(check_target(manifest, target, build, outputs))


def test_the_built_sample_passes(built: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("report", "paper", "linkedin"):
        assert target_issues(built, name, monkeypatch) == []


def test_a_forbidden_string_and_a_page_limit_fail(
    built: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    doc = built / DOC
    original = (doc / "doc.yaml").read_text()
    try:
        (doc / "doc.yaml").write_text(
            original.replace('forbidden: ["secret-repo"]', 'forbidden: ["Introduction"]').replace(
                "max: 2", "max: 0"
            )
        )
        messages = target_issues(built, "paper", monkeypatch)
        assert "forbidden string 'Introduction'" in messages
        assert any("over the limit of 0" in m for m in messages)
    finally:
        (doc / "doc.yaml").write_text(original)


def test_style_and_word_limits_fail(built: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = built / DOC
    source = doc / "src/linkedin.md"
    original = source.read_text()
    try:
        source.write_text("We utilize a pipeline — fast.\n")
        messages = target_issues(built, "linkedin", monkeypatch)
        assert any("banned 'utilize'" in m for m in messages)
        assert any(m.startswith("em dash") for m in messages)
        assert any("outside the limit 10 to 60" in m for m in messages)
    finally:
        source.write_text(original)


def test_images_in_comments_and_other_targets_are_not_checked(repo: Path) -> None:
    doc = repo / DOC
    (doc / "src/report.md").write_text("Text.\n<!-- ![x](assets/figures/nope.png) -->\n")
    tex = doc / "src/paper/main.tex"
    tex.write_text(
        tex.read_text().replace(
            r"\begin{document}", "\\begin{document}\n% \\includegraphics{assets/figures/nope.pdf}"
        )
    )
    manifest = load_manifest(doc)
    for name in ("report", "paper", "linkedin"):
        target = manifest.targets[name]
        assert errors(check_images(target, prepare(manifest, target, FACTS))) == [], name


def test_body_end_page_finds_a_heading_in_a_two_column_page() -> None:
    pages = [
        "Intro text                     more text",
        "a line of the left column        Limitations                 401",
        "References",
    ]
    assert body_end_page(pages, "Limitations") == 2
    assert body_end_page(["The limitations of X are", "end"], "Limitations") == 2


def test_latex_prose_drops_tables_math_and_references() -> None:
    tex = (
        r"\documentclass{article}\begin{document}"
        r"Results for EN--FR \citep{a2020} at $-$0.009. % a comment"
        "\n"
        r"\begin{tabular}{lr}x & -- \\\end{tabular}"
        r"A pause---like this. \textbf{Bold} text."
    )
    prose = latex_prose(tex)
    assert "EN–FR" in prose
    assert "—" in prose
    assert "–  " not in prose.replace("EN–FR", "")
    assert "a2020" not in prose and "comment" not in prose
    assert "Bold" in prose

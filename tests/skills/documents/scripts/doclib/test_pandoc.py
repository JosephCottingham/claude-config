from pathlib import Path

import pypandoc
import pytest
import yaml

from doclib.manifest import load_manifest
from doclib.pandoc import READER, metadata_file, rewrite_for_out

DOC = "docs/documents/sample"


def test_metadata_comes_from_the_manifest_and_null_drops_a_field(repo: Path) -> None:
    doc = repo / DOC
    path = doc / "doc.yaml"
    path.write_text(
        path.read_text().replace(
            "    style: writing-style\n  paper:",
            "    style: writing-style\n    variables: {title: null, fontsize: 11pt}\n  paper:",
        )
    )
    manifest = load_manifest(doc)
    target = manifest.targets["report"]
    meta = yaml.safe_load(metadata_file(manifest, target, doc).read_text())
    assert "title" not in meta
    assert meta["author"] == ["Test Author"]
    assert meta["fontsize"] == "11pt"


def test_md_output_paths_resolve_from_out(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(repo)
    manifest = load_manifest(Path(DOC))
    text = rewrite_for_out(
        "![a](assets/figures/plot.png) ![b](uses/shared.png) ![c](https://x/y.png)", manifest
    )
    assert "](../assets/figures/plot.png)" in text
    assert "](../../../assets/figures/shared.png)" in text
    assert "](https://x/y.png)" in text


def test_a_list_after_a_paragraph_line_stays_a_list() -> None:
    html = pypandoc.convert_text("Steps:\n1. first\n2. second\n", "html", format=READER)
    assert "<ol" in html and "<li>first</li>" in html

from pathlib import Path

import pytest

from doclib.manifest import ManifestError, load_manifest


def test_the_sample_manifest_loads(repo: Path) -> None:
    manifest = load_manifest(repo / "docs/documents/sample")
    assert set(manifest.targets) == {"report", "paper", "deck", "blog", "linkedin"}
    assert manifest.targets["report"].outputs == ("pdf", "docx", "md")
    assert manifest.targets["linkedin"].words == (10, 60)
    assert manifest.targets["report"].style is not None
    assert manifest.uses["shared"] == Path("docs/assets/figures/shared.png")
    assert manifest.command("python {doc}/build/facts.py").endswith("sample/build/facts.py")


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("title: Sample document", "titel: x", "unknown keys"),
        ("engine: pandoc", "engine: word", "engine must be one of"),
        ("source: src/report.md", "source: src/nope.md", "does not exist"),
        ("outputs: [pdf, docx, md]", "outputs: [pptx]", "cannot write"),
        ("template: acl\n", "\n", "needs a template"),
    ],
)
def test_invalid_manifests_fail(repo: Path, old: str, new: str, message: str) -> None:
    path = repo / "docs/documents/sample/doc.yaml"
    path.write_text(path.read_text().replace(old, new, 1))
    with pytest.raises(ManifestError, match=message):
        load_manifest(repo / "docs/documents/sample")

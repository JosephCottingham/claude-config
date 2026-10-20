from pathlib import Path

import pytest

from doclib.manifest import load_manifest
from doclib.posts import body, write_text
from doclib.workspace import prepare

DOC = "docs/documents/sample"
FACTS = {"score": {"text": "0.751", "source": "r"}, "latency": {"text": "320 ms", "source": "r"}}


def test_the_blog_folder_holds_the_post_and_its_images(built: Path) -> None:
    folder = built / DOC / "out/blog"
    assert "![A plot.](images/plot.png)" in (folder / "post.md").read_text()
    assert (folder / "images/plot.png").exists()


def test_the_linkedin_text_is_plain(built: Path) -> None:
    text = (built / DOC / "out/linkedin.txt").read_text()
    assert text.startswith("We cut the latency of our speech pipeline to 320 ms.")


def test_body_drops_front_matter_and_comments() -> None:
    assert body("---\ntitle: x\n---\nHello <!-- note --> world\n") == "Hello  world\n"


@pytest.mark.parametrize("line", ["# Heading", "- a bullet", "Some **bold** text", "1. step"])
def test_markup_in_a_text_post_fails(repo: Path, line: str) -> None:
    doc = repo / DOC
    (doc / "src/linkedin.md").write_text(f"{line}\n\nMore text.\n")
    manifest = load_manifest(doc)
    target = manifest.targets["linkedin"]
    with pytest.raises(ValueError, match="Markdown markup"):
        write_text(manifest, target, prepare(manifest, target, FACTS))

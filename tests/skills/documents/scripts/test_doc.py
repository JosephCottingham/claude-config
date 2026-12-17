import json
import subprocess
from pathlib import Path

import pytest
import yaml
from conftest import needs_tectonic, run_doc

DOC = "docs/documents/sample"


def test_build_writes_every_output_and_a_stamp(built: Path) -> None:
    out = built / DOC / "out"
    for name in (
        "report.pdf",
        "report.docx",
        "report.md",
        "paper.pdf",
        "deck.pptx",
        "blog/post.md",
        "linkedin.txt",
    ):
        assert (out / name).exists(), name
    assert set(json.loads((out / "BUILD.json").read_text())) == {
        "report",
        "paper",
        "deck",
        "blog",
        "linkedin",
    }
    assert json.loads((built / DOC / "build/facts.json").read_text())["latency"]["found"] == "320ms"


def test_check_passes_on_a_fresh_build(built: Path) -> None:
    result = run_doc(built, "check", DOC)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 errors" in result.stdout


def test_check_fails_when_a_source_changes_after_the_build(repo: Path) -> None:
    assert run_doc(repo, "build", DOC, "--target", "linkedin").returncode == 0
    (repo / DOC / "src/linkedin.md").write_text(
        "We cut the latency to {{fact:latency}}, and the score held at {{fact:score}} for all runs.\n"
    )
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 1
    assert "stale" in result.stdout


def test_check_fails_when_a_document_fact_source_changes(repo: Path) -> None:
    assert run_doc(repo, "build", DOC, "--target", "linkedin").returncode == 0
    (repo / "notes/adr.md").write_text("The ASR lookahead gives 330ms.\n")
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 1
    assert "no longer occurs in notes/adr.md" in result.stdout


def test_check_fails_on_an_unknown_placeholder(repo: Path) -> None:
    assert run_doc(repo, "build", DOC, "--target", "linkedin").returncode == 0
    (repo / DOC / "src/linkedin.md").write_text("A {{fact:ghost}} value.\n")
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 1
    assert "unknown fact keys ['ghost']" in result.stdout


def test_asset_add_copies_the_file_and_records_its_provenance(repo: Path) -> None:
    shot = repo / "shot.png"
    shot.write_bytes(b"png")
    result = run_doc(
        repo,
        "asset",
        "add",
        DOC,
        str(shot),
        "--kind",
        "screenshot",
        "--source",
        "http://localhost:3000",
        "--tool",
        "chrome-devtools MCP",
    )
    assert result.returncode == 0, result.stderr
    entries = yaml.safe_load((repo / DOC / "assets/SOURCES.yaml").read_text())
    entry = next(e for e in entries if e["file"] == "screenshots/shot.png")
    assert entry["tool"] == "chrome-devtools MCP"
    assert (repo / DOC / "assets/screenshots/shot.png").read_bytes() == b"png"


def test_asset_add_to_the_repo_library(repo: Path) -> None:
    logo = repo / "logo.svg"
    logo.write_text("<svg/>")
    result = run_doc(
        repo,
        "asset",
        "add",
        DOC,
        str(logo),
        "--kind",
        "external",
        "--source",
        "brand kit",
        "--license",
        "internal use",
        "--repo",
    )
    assert result.returncode == 0, result.stderr
    assert (repo / "docs/assets/external/logo.svg").exists()
    assert "external/logo.svg" in (repo / "docs/assets/SOURCES.yaml").read_text()


def test_layouts_lists_the_template(repo: Path) -> None:
    result = run_doc(repo, "layouts", "aws-summit-speaker-template.pptx")
    assert result.returncode == 0
    assert "'Title and image'" in result.stdout


@pytest.mark.parametrize(
    "kind",
    [
        pytest.param("article", marks=needs_tectonic),
        pytest.param("acl-paper", marks=needs_tectonic),
        "deck",
        "post",
        pytest.param("research-project", marks=needs_tectonic),
    ],
)
def test_each_scaffold_builds_and_checks_clean(tmp_path: Path, kind: str) -> None:
    doc = f"docs/documents/new-{kind}"
    result = run_doc(tmp_path, "new", kind, doc, "--title", "A new document")
    assert result.returncode == 0, result.stderr
    assert "__TITLE__" not in (tmp_path / doc / "doc.yaml").read_text()
    result = run_doc(tmp_path, "build", doc)
    assert result.returncode == 0, result.stdout + result.stderr
    result = run_doc(tmp_path, "check", doc)
    assert result.returncode == 0, result.stdout + result.stderr


def test_new_refuses_a_non_empty_directory(repo: Path) -> None:
    result = run_doc(repo, "new", "article", DOC)
    assert result.returncode != 0
    assert "not empty" in result.stderr


def test_an_edit_of_one_target_does_not_make_another_stale(repo: Path) -> None:
    assert run_doc(repo, "build", DOC, "--target", "linkedin").returncode == 0
    assert run_doc(repo, "build", DOC, "--target", "blog", "--skip-steps").returncode == 0
    (repo / DOC / "src/blog.md").write_text("# Changed\n\nThe score is {{fact:score}}.\n")
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 0, result.stdout
    result = run_doc(repo, "check", DOC, "--target", "blog")
    assert "stale" in result.stdout


def test_check_fails_when_gitignore_hides_the_build_code(repo: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / ".gitignore").write_text("build/\n")
    assert run_doc(repo, "build", DOC, "--target", "linkedin").returncode == 0
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 1
    assert "build/facts.py: ignored by .gitignore" in result.stdout
    cache = repo / DOC / "build" / "__pycache__" / "facts.cpython-312.pyc"
    cache.parent.mkdir(parents=True)
    cache.write_bytes(b"pyc")
    (repo / ".gitignore").write_text("build/\n!docs/**/build/\n__pycache__/\n")
    result = run_doc(repo, "check", DOC, "--target", "linkedin")
    assert result.returncode == 0, result.stdout


@needs_tectonic
def test_an_unchanged_target_is_not_rebuilt(repo: Path) -> None:
    assert run_doc(repo, "build", DOC, "--target", "report").returncode == 0
    pdf = repo / DOC / "out" / "report.pdf"
    before = pdf.read_bytes()
    result = run_doc(repo, "build", DOC, "--target", "report")
    assert "report: up to date" in result.stdout
    assert pdf.read_bytes() == before
    result = run_doc(repo, "build", DOC, "--target", "report", "--force")
    assert "out/report.pdf" in result.stdout

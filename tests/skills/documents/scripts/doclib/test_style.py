from pathlib import Path

from doclib.style import figure_dir


def test_figure_dir_of_a_source_directory(tmp_path: Path) -> None:
    script = tmp_path / "docs/documents/x/build/figures.py"
    assert figure_dir(str(script)) == tmp_path / "docs/documents/x/assets/figures"


def test_figure_dir_of_the_repo_asset_library(tmp_path: Path) -> None:
    script = tmp_path / "docs/assets/build/architecture.py"
    assert figure_dir(str(script)) == tmp_path / "docs/assets/figures"
    assert (tmp_path / "docs/assets/figures").is_dir()

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "skills/skill-creator/scripts"))

from quick_validate import extract_description, validate_skill


def write_skill(tmp_path: Path, frontmatter: str) -> Path:
    (tmp_path / "SKILL.md").write_text(f"---\n{frontmatter}\n---\n\n# Skill\n")
    return tmp_path


@pytest.mark.parametrize(
    ("frontmatter", "expected"),
    [
        ("name: a\ndescription: One line.", "One line."),
        ("name: a\ndescription: >-\n  First line\n  second line.", "First line second line."),
        ("name: a\ndescription: |\n  Literal\n\n  block.", "Literal block."),
        ("description: >\n  Folded.\nname: a", "Folded."),
        ("name: a", None),
    ],
)
def test_extract_description(frontmatter: str, expected: str | None) -> None:
    assert extract_description(frontmatter) == expected


def test_folded_description_without_brackets_is_valid(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "name: good-skill\ndescription: >-\n  Plain text.")
    assert validate_skill(skill) == (True, "Skill is valid!")


def test_folded_description_with_brackets_is_invalid(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "name: bad-skill\ndescription: >-\n  Uses a <tag>.")
    valid, message = validate_skill(skill)
    assert not valid
    assert "angle brackets" in message


def test_single_line_description_with_brackets_is_invalid(tmp_path: Path) -> None:
    skill = write_skill(tmp_path, "name: bad-skill\ndescription: Uses a <tag>.")
    assert not validate_skill(skill)[0]


@pytest.mark.parametrize("name", ["interview", "systems-thinking", "uv-monorepo", "project-design", "documents"])
def test_repo_skills_are_valid(name: str) -> None:
    assert validate_skill(ROOT / "skills" / name) == (True, "Skill is valid!")

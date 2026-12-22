from pathlib import Path

import pytest
import yaml

SKILLS = sorted((Path(__file__).resolve().parents[2] / "skills").glob("*/SKILL.md"))


@pytest.mark.parametrize("skill", SKILLS, ids=lambda path: path.parent.name)
def test_every_skill_has_a_header(skill: Path) -> None:
    opening, _, rest = skill.read_text().partition("---\n")
    header, closing, _ = rest.partition("\n---\n")
    assert not opening and closing, f"{skill.parent.name} has no header, so Codex skips it"
    fields = yaml.safe_load(header)
    assert fields.get("name") == skill.parent.name
    assert fields.get("description")

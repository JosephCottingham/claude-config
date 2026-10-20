"""Locations inside claude-config, found from this file's resolved path.

In a consuming repo, `.claude/skills` links to `.claude-shared/skills`, so the resolved path of
this file is inside the submodule, and `CONFIG_ROOT` is the submodule root.
"""

import shutil
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2]
CONFIG_ROOT = SKILL_DIR.parents[1]
TEMPLATES = CONFIG_ROOT / "templates"
SCAFFOLDS = SKILL_DIR / "assets" / "scaffolds"
SCRIPTS_DIR = SKILL_DIR / "scripts"
BANNED_WORDS = CONFIG_ROOT / "skills" / "writing-style" / "references" / "banned-words.md"


def tool(name: str) -> str:
    """Return the path of an external tool, or fail with an install hint."""
    found = shutil.which(name)
    local = Path.home() / ".local" / "bin" / name
    if found is None and local.exists():
        found = str(local)
    if found is None:
        raise FileNotFoundError(
            f"{name} is not installed; see scripts/ec2-bootstrap.sh in claude-config"
        )
    return found

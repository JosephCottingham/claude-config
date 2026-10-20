"""Fill {{fact:key}} placeholders with the fact texts. An unknown key is an error.

The `fact:` prefix keeps the placeholders apart from LaTeX groups, BibTeX braces, and YAML.
"""

import re

PLACEHOLDER = re.compile(r"\{\{fact:([A-Za-z0-9_.\-]+)\}\}")


class RenderError(ValueError):
    pass


def placeholders(text: str) -> list[str]:
    return PLACEHOLDER.findall(text)


def render(text: str, facts: dict[str, dict[str, str]], where: str = "") -> str:
    missing = sorted({key for key in placeholders(text) if key not in facts})
    if missing:
        raise RenderError(f"{where}: unknown fact keys {missing}")
    return PLACEHOLDER.sub(lambda m: facts[m.group(1)]["text"], text)

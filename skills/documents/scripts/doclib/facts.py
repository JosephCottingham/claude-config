"""Facts: every number of a document, with its source, in one JSON file.

A computed fact comes from a primary artifact (a result file, a log, git). A document fact
exists only in a document, such as an ADR: its `found` text must occur verbatim in the source,
or `Facts.doc` fails. `doc check` repeats this test, so a later edit of the source shows up.

Use from a document's build/facts.py (standard library only, so it runs in any environment):

    facts = Facts.for_script(__file__)
    facts.put("lora.term", num(0.75), "data/models/eval_summary.json")
    facts.doc("lat.asr", "320 ms", "docs/adr/007-latency.md", found="**320ms**")
    facts.save()
"""

import json
from pathlib import Path


class FactError(ValueError):
    pass


class Facts:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.items: dict[str, dict[str, str]] = {}

    @classmethod
    def for_script(cls, script: str) -> "Facts":
        """The facts file next to a build script: <source dir>/build/facts.json."""
        return cls(Path(script).resolve().parent / "facts.json")

    def put(self, key: str, text: str, source: str) -> str:
        if key in self.items:
            raise FactError(f"duplicate fact {key}")
        self.items[key] = {"text": text, "source": source}
        return text

    def doc(self, key: str, text: str, source: str, found: str | None = None) -> str:
        """A fact that only a document holds: `found` (default: the text) must occur in it."""
        needle = found or text
        if needle not in Path(source).read_text():
            raise FactError(f"{key}: {needle!r} not found in {source}")
        text = self.put(key, text, source)
        self.items[key]["found"] = needle
        return text

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.items, indent=1, ensure_ascii=False) + "\n")


def num(value: float, digits: int = 3, sign: bool = False) -> str:
    return f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"


def load(path: Path) -> dict[str, dict[str, str]]:
    if not path.exists():
        return {}
    data: dict[str, dict[str, str]] = json.loads(path.read_text())
    return data


def stale_document_facts(items: dict[str, dict[str, str]], root: Path) -> list[str]:
    """The document facts whose text no longer occurs in their source file."""
    errors = []
    for key, item in items.items():
        if "found" not in item:
            continue
        source = root / item["source"]
        if not source.exists():
            errors.append(f"{key}: source {item['source']} is missing")
        elif item["found"] not in source.read_text():
            errors.append(f"{key}: {item['found']!r} no longer occurs in {item['source']}")
    return errors

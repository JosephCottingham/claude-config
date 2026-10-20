"""Load and validate doc.yaml, the manifest of a document source directory."""

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ENGINES: dict[str, set[str]] = {
    "latex": {"pdf"},
    "pandoc": {"pdf", "docx", "md"},
    "pptx": {"pptx"},
    "markdown": {"md"},
    "text": {"txt"},
}
DEFAULT_OUTPUTS = {
    "latex": ["pdf"],
    "pandoc": ["pdf"],
    "pptx": ["pptx"],
    "markdown": ["md"],
    "text": ["txt"],
}
TOP_KEYS = {"title", "subtitle", "authors", "date", "uses", "steps", "checks", "targets"}
TARGET_KEYS = {
    "engine",
    "source",
    "outputs",
    "template",
    "style",
    "limits",
    "body_pages",
    "forbidden",
    "variables",
}


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class Style:
    base: str
    allow: tuple[str, ...] = ()


@dataclass(frozen=True)
class Target:
    name: str
    engine: str
    source: Path
    outputs: tuple[str, ...]
    template: str | None = None
    style: Style | None = None
    words: tuple[int, int] | None = None
    body_pages: dict[str, object] | None = None
    forbidden: tuple[str, ...] = ()
    variables: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class Manifest:
    root: Path
    title: str
    subtitle: str | None
    authors: tuple[str, ...]
    date: str | None
    uses: dict[str, Path]
    steps: tuple[str, ...]
    checks: tuple[str, ...]
    targets: dict[str, Target]

    @property
    def facts_path(self) -> Path:
        return self.root / "build" / "facts.json"

    @property
    def out_dir(self) -> Path:
        return self.root / "out"

    def cache(self, *parts: str) -> Path:
        return self.root.joinpath(".cache", *parts)

    def command(self, template: str) -> str:
        return template.replace("{doc}", str(self.root))


def _style(raw: object, name: str) -> Style | None:
    if raw is None:
        return None
    if isinstance(raw, str):
        return Style(raw)
    if isinstance(raw, dict) and "base" in raw:
        return Style(str(raw["base"]), tuple(str(a) for a in raw.get("allow", [])))
    raise ManifestError(f"target {name}: style must be a name or {{base, allow}}")


def _target(name: str, raw: dict[str, object], root: Path) -> Target:
    unknown = set(raw) - TARGET_KEYS
    if unknown:
        raise ManifestError(f"target {name}: unknown keys {sorted(unknown)}")
    engine = str(raw.get("engine", ""))
    if engine not in ENGINES:
        raise ManifestError(f"target {name}: engine must be one of {sorted(ENGINES)}")
    source = Path(str(raw.get("source", "")))
    if not (root / source).is_file():
        raise ManifestError(f"target {name}: source {source} does not exist")
    outputs = tuple(raw.get("outputs", DEFAULT_OUTPUTS[engine]))  # type: ignore[call-overload]
    bad = set(outputs) - ENGINES[engine]
    if bad:
        raise ManifestError(f"target {name}: engine {engine} cannot write {sorted(bad)}")
    if engine in {"latex", "pptx"} and not raw.get("template"):
        raise ManifestError(f"target {name}: engine {engine} needs a template")
    limits = raw.get("limits") or {}
    words = limits.get("words") if isinstance(limits, dict) else None
    return Target(
        name=name,
        engine=engine,
        source=source,
        outputs=outputs,
        template=str(raw["template"]) if raw.get("template") else None,
        style=_style(raw.get("style"), name),
        words=(int(words[0]), int(words[1])) if words else None,
        body_pages=raw.get("body_pages"),  # type: ignore[arg-type]
        forbidden=tuple(str(f) for f in raw.get("forbidden", [])),  # type: ignore[attr-defined]
        variables=dict(raw.get("variables", {})),  # type: ignore[call-overload]
    )


def load_manifest(doc_dir: Path) -> Manifest:
    path = doc_dir / "doc.yaml"
    if not path.exists():
        raise ManifestError(f"{path} does not exist")
    raw = yaml.safe_load(path.read_text()) or {}
    unknown = set(raw) - TOP_KEYS
    if unknown:
        raise ManifestError(f"{path}: unknown keys {sorted(unknown)}")
    if not raw.get("targets"):
        raise ManifestError(f"{path}: no targets")
    return Manifest(
        root=doc_dir,
        title=str(raw.get("title", doc_dir.name)),
        subtitle=raw.get("subtitle"),
        authors=tuple(raw.get("authors", [])),
        date=str(raw["date"]) if raw.get("date") else None,
        uses={str(alias): Path(p) for alias, p in (raw.get("uses") or {}).items()},
        steps=tuple(raw.get("steps", [])),
        checks=tuple(raw.get("checks", [])),
        targets={name: _target(name, spec, doc_dir) for name, spec in raw["targets"].items()},
    )

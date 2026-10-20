"""The generic checks of `doc check`. Each returns a list of issues; any error fails the check."""

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pypandoc
import yaml
from pptx import Presentation

from doclib.facts import stale_document_facts
from doclib.manifest import Manifest, Target
from doclib.paths import BANNED_WORDS, tool
from doclib.slides import deck_text
from doclib.style_rules import find, load_rules, word_count

PROVENANCE_DIRS = ("screenshots", "external")
MD_IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
TEX_IMAGE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
YAML_IMAGE = re.compile(r"\bimage:\s*['\"]?([^'\"\s,}]+)")
CITE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]+)\}")
BIB_KEY = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
TEX_COMMENT = re.compile(r"(?<!\\)%.*$", re.MULTILINE)
TEX_DATA_ENVS = (
    "tabular",
    "tabular*",
    "algorithmic",
    "equation",
    "equation*",
    "align",
    "align*",
    "thebibliography",
)
TEX_REF_COMMANDS = re.compile(
    r"\\(cite[pt]?|ref|label|includegraphics|bibliography|bibliographystyle|url|setlength|usepackage)"
    r"\*?(\[[^\]]*\])*\{[^}]*\}"
)


@dataclass(frozen=True)
class Issue:
    level: str
    where: str
    message: str

    def __str__(self) -> str:
        return f"{self.level.upper():7s} {self.where}: {self.message}"


def check_uses(manifest: Manifest) -> list[Issue]:
    return [
        Issue("error", f"uses.{alias}", f"{path} does not exist")
        for alias, path in manifest.uses.items()
        if not path.exists()
    ]


def check_facts(facts: dict[str, dict[str, str]]) -> list[Issue]:
    return [Issue("error", "facts", message) for message in stale_document_facts(facts, Path.cwd())]


def check_provenance(assets_dir: Path) -> list[Issue]:
    """Each file in screenshots/ and external/ needs a SOURCES.yaml entry, and each entry a file."""
    if not assets_dir.exists():
        return []
    sources = assets_dir / "SOURCES.yaml"
    entries = yaml.safe_load(sources.read_text()) if sources.exists() else []
    listed = {str(entry["file"]) for entry in entries or []}
    files = {
        str(p.relative_to(assets_dir))
        for d in PROVENANCE_DIRS
        if (assets_dir / d).exists()
        for p in (assets_dir / d).rglob("*")
        if p.is_file()
    }
    issues = [
        Issue("error", str(assets_dir / f), "no SOURCES.yaml entry") for f in sorted(files - listed)
    ]
    issues += [
        Issue("error", str(sources), f"entry {f} has no file") for f in sorted(listed - files)
    ]
    for entry in entries or []:
        missing = {"file", "source", "captured"} - set(entry)
        if missing:
            issues.append(
                Issue("error", str(sources), f"entry {entry.get('file')} lacks {sorted(missing)}")
            )
    return issues


def _resolves(path: str, build: Path, base: Path) -> bool:
    candidates = [build / path, base / path]
    if not Path(path).suffix:
        candidates += [
            c.with_suffix(s) for c in list(candidates) for s in (".pdf", ".png", ".jpg", ".jpeg")
        ]
    return any(c.exists() for c in candidates)


def target_sources(target: Target, build: Path) -> list[Path]:
    """The rendered files of one target: its source, plus the other .tex files of a LaTeX target."""
    main = build / target.source
    if target.engine == "latex":
        return sorted(main.parent.rglob("*.tex"))
    return [main]


def strip_comments(text: str, suffix: str) -> str:
    if suffix == ".tex":
        return TEX_COMMENT.sub("", text)
    if suffix == ".md":
        return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    return re.sub(r"(?m)^\s*#.*$", "", text)


def check_images(target: Target, build: Path) -> list[Issue]:
    issues = []
    for source in target_sources(target, build):
        text = strip_comments(source.read_text(), source.suffix)
        pattern = {".md": MD_IMAGE, ".tex": TEX_IMAGE}.get(source.suffix, YAML_IMAGE)
        for path in pattern.findall(text):
            if path.startswith(("http://", "https://")) or _resolves(path, build, source.parent):
                continue
            issues.append(
                Issue(
                    "error",
                    f"{target.name}:{source.relative_to(build)}",
                    f"image {path} does not exist",
                )
            )
    return issues


def check_citations(target: Target, build: Path) -> list[Issue]:
    keys = {k for bib in build.rglob("*.bib") for k in BIB_KEY.findall(bib.read_text())}
    cited = {
        k.strip()
        for tex in target_sources(target, build)
        for group in CITE.findall(strip_comments(tex.read_text(), ".tex"))
        for k in group.split(",")
    }
    return [
        Issue("error", target.name, f"citation {k} is not in any .bib file")
        for k in sorted(cited - keys)
    ]


def pdf_pages(pdf: Path) -> list[str]:
    text = subprocess.run(
        [tool("pdftotext"), "-layout", str(pdf), "-"], capture_output=True, text=True, check=True
    ).stdout
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def body_end_page(pages: list[str], marker: str) -> int:
    """The page of the first heading `marker`, alone in its line or column; else the last page."""
    pattern = re.compile(rf"(^|\s{{2,}}){re.escape(marker)}(\s{{2,}}|\s*$)", re.MULTILINE)
    return next(
        (i + 1 for i, page in enumerate(pages) if marker and pattern.search(page)), len(pages)
    )


def latex_prose(text: str) -> str:
    """The prose of a LaTeX source: no comments, tables, math, algorithms, or bibliography."""
    text = strip_comments(text, ".tex").split("\\begin{document}", 1)[-1]
    for env in TEX_DATA_ENVS:
        name = re.escape(env)
        text = re.sub(rf"\\begin\{{{name}\}}.*?\\end\{{{name}\}}", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$[^$]*\$", " ", text)
    text = TEX_REF_COMMANDS.sub(" ", text)
    text = text.replace("---", "—").replace("--", "–")
    text = re.sub(r"\\[A-Za-z@]+\*?(\[[^\]]*\])?", " ", text)
    return re.sub(r"[{}~]", " ", text)


def clean_markdown(text: str) -> str:
    text = FRONT_MATTER.sub("", text)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\{[^}]*\}", " ", text)
    text = re.sub(r"\\[A-Za-z]+", " ", text)
    return text


def prose(manifest: Manifest, target: Target, build: Path, outputs: list[Path]) -> str:
    """The reader-facing text of a target, for the style, word, and forbidden-string checks."""
    if target.engine in {"pandoc", "markdown", "text"}:
        return clean_markdown((build / target.source).read_text())
    if target.engine == "pptx":
        return deck_text(Presentation(str(outputs[0])))
    return "\n".join(latex_prose(tex.read_text()) for tex in target_sources(target, build))


def output_text(path: Path) -> str:
    if path.suffix == ".pdf":
        return "\n".join(pdf_pages(path))
    if path.suffix == ".docx":
        return str(pypandoc.convert_file(str(path), "plain"))
    if path.suffix == ".pptx":
        return deck_text(Presentation(str(path)))
    return path.read_text()


def check_target(
    manifest: Manifest, target: Target, build: Path, outputs: list[Path]
) -> list[Issue]:
    issues = check_images(target, build)
    if target.engine == "latex":
        issues += check_citations(target, build)
    for path in outputs:
        if not path.exists():
            issues.append(Issue("error", target.name, f"output {path} was not built"))
            continue
        text = output_text(path)
        issues += [
            Issue("error", f"{target.name}:{path.name}", f"forbidden string {s!r}")
            for s in target.forbidden
            if s in text
        ]
    pdfs = [p for p in outputs if p.suffix == ".pdf" and p.exists()]
    if target.body_pages and pdfs:
        pages = pdf_pages(pdfs[0])
        marker = str(target.body_pages.get("end_marker", ""))
        limit = int(target.body_pages["max"])  # type: ignore[call-overload]
        body = body_end_page(pages, marker)
        if body > limit:
            issues.append(
                Issue(
                    "error", target.name, f"the body ends on page {body}, over the limit of {limit}"
                )
            )
    text = (
        prose(manifest, target, build, outputs)
        if outputs and all(p.exists() for p in outputs)
        else ""
    )
    if target.style:
        rules = load_rules(BANNED_WORDS)
        for is_error, message in find(text, rules, target.style.allow):
            issues.append(
                Issue("error" if is_error else "warning", f"{target.name} style", message)
            )
    if target.words:
        count = word_count(text)
        low, high = target.words
        if not low <= count <= high:
            issues.append(
                Issue("error", target.name, f"{count} words, outside the limit {low} to {high}")
            )
    return issues


TRACKED = ("doc.yaml", "src", "build", "assets", "out")


def check_tracked(manifest: Manifest) -> list[Issue]:
    """Each file that the source directory must track is not ignored by .gitignore.

    Repos often ignore build/ (Python packaging) and *.log, which would silently drop the
    document code and data snapshots from git. Outside a git repo the check is skipped.
    """
    files = []
    for name in TRACKED:
        path = manifest.root / name
        found = [path] if path.is_file() else [p for p in path.rglob("*") if p.is_file()]
        files += [f for f in found if "__pycache__" not in f.parts and f.suffix != ".pyc"]
    if not files:
        return []
    result = subprocess.run(
        ["git", "check-ignore", "--stdin"],
        input="\n".join(str(f) for f in files),
        capture_output=True,
        text=True,
    )
    if result.returncode not in (0, 1):
        return []
    return [
        Issue("error", path, "ignored by .gitignore; add a negation such as !docs/**/build/")
        for path in result.stdout.splitlines()
    ]


def run_commands(
    manifest: Manifest, commands: tuple[str, ...], env: dict[str, str], what: str
) -> list[Issue]:
    issues = []
    for command in commands:
        result = subprocess.run(
            manifest.command(command), shell=True, env=env, capture_output=True, text=True
        )
        if result.returncode != 0:
            tail = (result.stdout + result.stderr).strip().splitlines()[-5:]
            issues.append(
                Issue("error", what, f"`{command}` exited {result.returncode}: " + " | ".join(tail))
            )
    return issues

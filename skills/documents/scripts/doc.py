# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml>=6", "pypandoc_binary>=1.15", "python-pptx>=1.0"]
# ///
"""Build, check, and review document source directories (see skills/documents/SKILL.md).

Run from the repo root:
    uv run .claude/skills/documents/scripts/doc.py build docs/documents/<slug>
    uv run .claude/skills/documents/scripts/doc.py check docs/documents/<slug>
"""

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import yaml

from doclib.checks import (
    Issue,
    check_facts,
    check_provenance,
    check_target,
    check_tracked,
    check_uses,
    run_commands,
    target_sources,
)
from doclib.facts import load
from doclib.latex import compile_latex, template_dir
from doclib.manifest import Manifest, Target, load_manifest
from doclib.pandoc import convert
from doclib.paths import SCAFFOLDS, SCRIPTS_DIR, TEMPLATES
from doclib.posts import write_markdown, write_text
from doclib.qa import render_pages
from doclib.render import RenderError
from doclib.slides import build_deck, describe_layouts, template_path
from doclib.workspace import prepare

ENGINES: dict[str, Callable[[Manifest, Target, Path], list[Path]]] = {
    "latex": compile_latex,
    "pandoc": convert,
    "pptx": build_deck,
    "markdown": write_markdown,
    "text": write_text,
}
REPO_ASSETS = Path("docs/assets")


def step_env(manifest: Manifest) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (str(SCRIPTS_DIR), env.get("PYTHONPATH", "")) if p
    )
    env["DOC_DIR"] = str(manifest.root.resolve())
    return env


def expected_outputs(manifest: Manifest, target: Target) -> list[Path]:
    if target.engine == "markdown":
        return [manifest.out_dir / target.name / "post.md"]
    return [manifest.out_dir / f"{target.name}.{fmt}" for fmt in target.outputs]


def template_files(target: Target) -> list[Path]:
    if target.engine == "latex" and target.template:
        return sorted(p for p in template_dir(target.template).iterdir() if p.is_file())
    if target.engine == "pptx" and target.template:
        return [template_path(target.template)]
    if target.engine == "pandoc":
        return sorted((TEMPLATES / "pandoc").glob("*"))
    return []


def input_digest(manifest: Manifest, target: Target, build: Path) -> str:
    """A hash of everything one target's output depends on: its rendered sources, the assets,
    the `uses` files, and the template. An edit of another target's source does not count."""
    digest = hashlib.sha256()
    sources = target_sources(target, build)
    if target.engine == "latex":
        sources += sorted((build / "src").rglob("*.bib"))
    assets = manifest.root / "assets"
    named: list[tuple[str, Path]] = [(str(p.relative_to(build)), p) for p in sources]
    if assets.exists():
        named += [
            (f"assets/{p.relative_to(assets)}", p) for p in sorted(assets.rglob("*")) if p.is_file()
        ]
    named += [(f"uses/{alias}", path) for alias, path in sorted(manifest.uses.items())]
    named += [(f"template/{p.name}", p) for p in template_files(target)]
    for name, path in named:
        digest.update(name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def selected(manifest: Manifest, name: str | None) -> list[Target]:
    if name is None:
        return list(manifest.targets.values())
    if name not in manifest.targets:
        sys.exit(f"no target {name!r}; targets: {sorted(manifest.targets)}")
    return [manifest.targets[name]]


def report(issues: list[Issue]) -> int:
    for issue in issues:
        print(issue)
    errors = sum(issue.level == "error" for issue in issues)
    print(f"{errors} errors, {len(issues) - errors} warnings")
    return 1 if errors else 0


def cmd_build(args: argparse.Namespace) -> int:
    manifest = load_manifest(Path(args.dir))
    issues = check_uses(manifest)
    if issues:
        return report(issues)
    if not args.skip_steps:
        issues = run_commands(manifest, manifest.steps, step_env(manifest), "steps")
        if issues:
            return report(issues)
    facts = load(manifest.facts_path)
    stamp_path = manifest.out_dir / "BUILD.json"
    stamps = json.loads(stamp_path.read_text()) if stamp_path.exists() else {}
    for target in selected(manifest, args.target):
        build = prepare(manifest, target, facts)
        digest = input_digest(manifest, target, build)
        outputs = expected_outputs(manifest, target)
        if (
            not args.force
            and stamps.get(target.name) == digest
            and all(p.exists() for p in outputs)
        ):
            print(f"{target.name}: up to date")
            continue
        stamps[target.name] = digest
        for path in ENGINES[target.engine](manifest, target, build):
            print(path)
    manifest.out_dir.mkdir(exist_ok=True)
    stamp_path.write_text(json.dumps(dict(sorted(stamps.items())), indent=1) + "\n")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    manifest = load_manifest(Path(args.dir))
    facts = load(manifest.facts_path)
    issues = check_uses(manifest) + check_facts(facts) + check_tracked(manifest)
    issues += check_provenance(manifest.root / "assets") + check_provenance(REPO_ASSETS)
    stamp_path = manifest.out_dir / "BUILD.json"
    stamps = json.loads(stamp_path.read_text()) if stamp_path.exists() else {}
    for target in selected(manifest, args.target):
        try:
            build = prepare(manifest, target, facts)
        except RenderError as error:
            issues.append(Issue("error", target.name, str(error)))
            continue
        if stamps.get(target.name) != input_digest(manifest, target, build):
            issues.append(
                Issue("error", target.name, "the outputs are stale or missing; run doc.py build")
            )
        issues += check_target(manifest, target, build, expected_outputs(manifest, target))
    issues += run_commands(manifest, manifest.checks, step_env(manifest), "checks")
    return report(issues)


def cmd_qa(args: argparse.Namespace) -> int:
    manifest = load_manifest(Path(args.dir))
    for target in selected(manifest, args.target):
        for image in render_pages(
            expected_outputs(manifest, target), manifest.cache("qa", target.name)
        ):
            print(image)
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    scaffold = SCAFFOLDS / args.kind
    dest = Path(args.dir)
    if not scaffold.is_dir():
        sys.exit(f"no scaffold {args.kind!r}; kinds: {sorted(p.name for p in SCAFFOLDS.iterdir())}")
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} exists and is not empty")
    author = (
        subprocess.run(
            ["git", "config", "user.name"], capture_output=True, text=True
        ).stdout.strip()
        or "Author"
    )
    values = {
        "__TITLE__": args.title or dest.name,
        "__AUTHOR__": author,
        "__DATE__": datetime.date.today().isoformat(),
        "__DOC__": str(dest),
    }
    for path in sorted(scaffold.rglob("*")):
        out = dest / path.relative_to(scaffold)
        if path.is_dir():
            out.mkdir(parents=True, exist_ok=True)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        text = path.read_text()
        for key, value in values.items():
            text = text.replace(key, value)
        out.write_text(text)
    print(f"created {dest} from the {args.kind} scaffold")
    return 0


def cmd_asset(args: argparse.Namespace) -> int:
    owner = REPO_ASSETS if args.repo else Path(args.dir) / "assets"
    folder = owner / ("screenshots" if args.kind == "screenshot" else "external")
    folder.mkdir(parents=True, exist_ok=True)
    source_file = Path(args.file)
    dest = folder / (args.name or source_file.name)
    shutil.copy2(source_file, dest)
    sources = owner / "SOURCES.yaml"
    entries = yaml.safe_load(sources.read_text()) if sources.exists() else []
    entries = [e for e in entries or [] if e["file"] != str(dest.relative_to(owner))]
    entry = {
        "file": str(dest.relative_to(owner)),
        "kind": args.kind,
        "source": args.source,
        "captured": datetime.date.today().isoformat(),
    }
    entry.update(
        {
            k: v
            for k, v in (("tool", args.tool), ("note", args.note), ("license", args.license))
            if v
        }
    )
    entries.append(entry)
    sources.write_text(
        yaml.safe_dump(
            sorted(entries, key=lambda e: e["file"]), sort_keys=False, allow_unicode=True
        )
    )
    print(f"{dest} recorded in {sources}")
    return 0


def cmd_layouts(args: argparse.Namespace) -> int:
    for line in describe_layouts(template_path(args.template)):
        print(line)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="doc.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func, help_text in (
        ("build", cmd_build, "run the steps and build the outputs"),
        ("check", cmd_check, "check sources, facts, assets, and outputs"),
        ("qa", cmd_qa, "render page and slide images"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("dir")
        p.add_argument("--target")
        if name == "build":
            p.add_argument(
                "--skip-steps", action="store_true", help="reuse build/facts.json and the figures"
            )
            p.add_argument(
                "--force",
                action="store_true",
                help="rebuild a target even if its inputs did not change",
            )
        p.set_defaults(func=func)
    p = sub.add_parser("new", help="create a source directory from a scaffold")
    p.add_argument("kind")
    p.add_argument("dir")
    p.add_argument("--title")
    p.set_defaults(func=cmd_new)
    p = sub.add_parser("asset", help="add a screenshot or an external file with its provenance")
    p.add_argument("action", choices=["add"])
    p.add_argument("dir")
    p.add_argument("file")
    p.add_argument("--kind", choices=["screenshot", "external"], required=True)
    p.add_argument(
        "--source", required=True, help="where it comes from: a URL, an app state, a document"
    )
    p.add_argument("--name", help="the file name in the assets folder")
    p.add_argument("--tool", help="how it was captured, for example chrome-devtools MCP")
    p.add_argument("--note", help="crop, redaction, or other edits")
    p.add_argument("--license", help="the license of an external file")
    p.add_argument(
        "--repo", action="store_true", help="add it to docs/assets/ instead of the document"
    )
    p.set_defaults(func=cmd_asset)
    p = sub.add_parser("layouts", help="list the layouts and placeholders of a PowerPoint template")
    p.add_argument("template")
    p.set_defaults(func=cmd_layouts)
    args = parser.parse_args()
    result: int = args.func(args)
    return result


if __name__ == "__main__":
    sys.exit(main())

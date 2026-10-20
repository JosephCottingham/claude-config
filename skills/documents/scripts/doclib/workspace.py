"""The build directory of a target: `.cache/<target>/` mirrors the source directory root.

It holds a copy of `src/` with the placeholders filled, a link `assets` to the document assets,
and `uses/<alias><suffix>` links to assets that other directories own. So a source can write
`assets/figures/x.pdf` or `uses/frontier.png`, and every engine resolves the same path.
"""

import shutil
from pathlib import Path

from doclib.manifest import Manifest, Target
from doclib.render import render

TEXT_SUFFIXES = {".md", ".tex", ".yaml", ".yml", ".bib", ".txt", ".csv", ".json", ".sty", ".cls"}


def uses_links(manifest: Manifest) -> dict[str, Path]:
    """Map `uses/<alias><suffix>` to the repo file it stands for."""
    return {f"uses/{alias}{path.suffix}": path for alias, path in manifest.uses.items()}


def prepare(manifest: Manifest, target: Target, facts: dict[str, dict[str, str]]) -> Path:
    build = manifest.cache(target.name)
    if build.exists():
        shutil.rmtree(build)
    build.mkdir(parents=True)
    src = manifest.root / "src"
    for path in sorted(src.rglob("*")):
        rel = path.relative_to(manifest.root)
        dest = build / rel
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        elif path.suffix in TEXT_SUFFIXES:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render(path.read_text(), facts, str(rel)))
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    assets = manifest.root / "assets"
    if assets.exists():
        (build / "assets").symlink_to(assets.resolve(), target_is_directory=True)
    for link, path in uses_links(manifest).items():
        dest = build / link
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(path.resolve())
    return build

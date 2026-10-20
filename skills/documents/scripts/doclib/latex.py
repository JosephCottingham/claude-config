"""The latex engine: Tectonic compiles the target source with a template from templates/latex/."""

import shutil
import subprocess
from pathlib import Path

from doclib.manifest import Manifest, Target
from doclib.paths import TEMPLATES, tool


def template_dir(name: str) -> Path:
    path = TEMPLATES / "latex" / name
    if not path.is_dir():
        raise FileNotFoundError(f"no LaTeX template {name!r} in {TEMPLATES / 'latex'}")
    return path


def compile_latex(manifest: Manifest, target: Target, build: Path) -> list[Path]:
    main = build / target.source
    assert target.template is not None
    for path in template_dir(target.template).iterdir():
        if path.is_file() and path.name != "README.md":
            shutil.copy2(path, main.parent / path.name)
    log = build / "tectonic.log"
    result = subprocess.run(
        [
            tool("tectonic"),
            "-Z",
            f"search-path={build.resolve()}",
            "-Z",
            f"search-path={(build / 'src').resolve()}",
            "--keep-logs",
            main.name,
        ],
        cwd=main.parent,
        capture_output=True,
        text=True,
    )
    log.write_text(result.stdout + result.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"tectonic failed for {target.name}; see {log}")
    manifest.out_dir.mkdir(exist_ok=True)
    out = manifest.out_dir / f"{target.name}.pdf"
    shutil.copy2(main.with_suffix(".pdf"), out)
    return [out]

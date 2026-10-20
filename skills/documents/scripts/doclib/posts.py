"""The post engines: `markdown` for blog posts and `text` for LinkedIn posts.

`markdown` writes out/<target>/post.md and copies each referenced image to out/<target>/images/,
so the folder can be pasted into a blog editor or uploaded as is. `text` writes out/<target>.txt
without front matter or comments, and fails on Markdown markup, because LinkedIn shows it raw.
"""

import re
import shutil
from pathlib import Path

from doclib.manifest import Manifest, Target

FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
IMAGE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)")
MARKUP = re.compile(r"^(#{1,6} |[-*+] |\d+\. |> )|\*\*|__|`", re.MULTILINE)


def body(text: str) -> str:
    return COMMENT.sub("", FRONT_MATTER.sub("", text)).strip() + "\n"


def write_markdown(manifest: Manifest, target: Target, build: Path) -> list[Path]:
    source = build / target.source
    folder = manifest.out_dir / target.name
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "images").mkdir(parents=True)

    def copy(match: re.Match[str]) -> str:
        path = match.group(2)
        if path.startswith(("http://", "https://")):
            return match.group(0)
        file = (build / path) if (build / path).exists() else (source.parent / path)
        if not file.exists():
            raise FileNotFoundError(f"{target.name}: image {path} does not exist")
        shutil.copy2(file.resolve(), folder / "images" / file.name)
        return f"{match.group(1)}images/{file.name}"

    out = folder / "post.md"
    out.write_text(IMAGE.sub(copy, source.read_text()))
    return [out]


def write_text(manifest: Manifest, target: Target, build: Path) -> list[Path]:
    text = body((build / target.source).read_text())
    markup = sorted({m.group(0).strip() for m in MARKUP.finditer(text)})
    if markup:
        raise ValueError(f"{target.name}: plain-text post contains Markdown markup {markup}")
    manifest.out_dir.mkdir(exist_ok=True)
    out = manifest.out_dir / f"{target.name}.txt"
    out.write_text(text)
    return [out]

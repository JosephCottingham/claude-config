"""The pandoc engine: Markdown to PDF (Tectonic), DOCX (templates/pandoc/), and Markdown.

The manifest metadata (title, authors, date) goes in a metadata file, so the YAML front matter
of the source wins when it sets the same field. A target sets `variables: {title: null}` to drop
a field, for example when the source starts with its own `# Title` heading. The `md` output is
the rendered Markdown with its asset paths rewritten for `out/`, so it reads on GitHub. The reader
accepts a list right after a paragraph line, as GitHub does.
"""

import os
import re
import shutil
from pathlib import Path

import pypandoc
import yaml

from doclib.manifest import Manifest, Target
from doclib.paths import TEMPLATES, tool
from doclib.workspace import uses_links

IMAGE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)")
READER = "markdown+lists_without_preceding_blankline"


def metadata_file(manifest: Manifest, target: Target, build: Path) -> Path:
    meta: dict[str, object] = {"title": manifest.title}
    if manifest.subtitle:
        meta["subtitle"] = manifest.subtitle
    if manifest.authors:
        meta["author"] = list(manifest.authors)
    if manifest.date:
        meta["date"] = manifest.date
    meta.update(target.variables)
    meta = {key: value for key, value in meta.items() if value is not None}
    path = build / f"{target.name}.meta.yaml"
    path.write_text(yaml.safe_dump(meta, allow_unicode=True))
    return path


def rewrite_for_out(text: str, manifest: Manifest) -> str:
    """Rewrite the image paths of rendered Markdown so that they resolve from out/."""
    links = uses_links(manifest)

    def fix(match: re.Match[str]) -> str:
        path = match.group(2)
        if path.startswith("assets/"):
            return match.group(1) + "../" + path
        if path in links:
            return match.group(1) + os.path.relpath(links[path], manifest.out_dir)
        return match.group(0)

    return IMAGE.sub(fix, text)


def convert(manifest: Manifest, target: Target, build: Path) -> list[Path]:
    source = build / target.source
    common = [
        f"--resource-path={build}{os.pathsep}{source.parent}",
        f"--metadata-file={metadata_file(manifest, target, build)}",
    ]
    manifest.out_dir.mkdir(exist_ok=True)
    outputs = []
    for fmt in target.outputs:
        out = manifest.out_dir / f"{target.name}.{fmt}"
        if fmt == "pdf":
            args = [
                *common,
                f"--pdf-engine={tool('tectonic')}",
                f"--include-in-header={TEMPLATES / 'pandoc' / 'header.tex'}",
            ]
            pypandoc.convert_file(
                str(source), "pdf", format=READER, outputfile=str(build / out.name), extra_args=args
            )
            shutil.copy2(build / out.name, out)
        elif fmt == "docx":
            args = [*common, f"--reference-doc={TEMPLATES / 'pandoc' / 'reference.docx'}"]
            pypandoc.convert_file(
                str(source), "docx", format=READER, outputfile=str(out), extra_args=args
            )
        elif fmt == "md":
            out.write_text(rewrite_for_out(source.read_text(), manifest))
        outputs.append(out)
    return outputs

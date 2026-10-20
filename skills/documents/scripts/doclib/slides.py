"""The pptx engine: deck.yaml to PPTX from a template in templates/powerpoint/.

It enforces the pptx-builder hard rules: copy the template and never change it; use only the
template's named layouts; fill placeholders (by idx) and remove the ones a slide does not use;
remove the example slides with their parts; fail on leftover prompt text.

deck.yaml:

    slides:
      - layout: "Title and Bulleted Content"
        fill:
          0: "Slide title"
          12: ["First bullet", ["Sub bullet"], "Second bullet"]
        notes: "Speaker notes."
      - layout: "Title and image"
        fill: {0: "A figure", 12: {image: assets/figures/x.png, fit: contain}}
      - layout: "Title only"
        fill: {0: "A table"}
        table: {columns: [Row, Value], rows: [[a, "1.0"]], font_size: 14}
"""

import hashlib
import shutil
from pathlib import Path

import yaml
from pptx import Presentation
from pptx.presentation import Presentation as PresentationType
from pptx.slide import Slide, SlideLayout
from pptx.util import Emu, Inches, Pt

from doclib.manifest import Manifest, Target
from doclib.paths import TEMPLATES

LEFTOVER = ("Click to add", "Lorem ipsum")
MARGIN = Inches(0.55)


class DeckError(ValueError):
    pass


def template_path(name: str) -> Path:
    path = TEMPLATES / "powerpoint" / name
    if not path.is_file():
        raise DeckError(f"no PowerPoint template {name!r} in {TEMPLATES / 'powerpoint'}")
    return path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def remove_all_slides(prs: PresentationType) -> None:
    ids = prs.slides._sldIdLst
    for slide_id in list(ids):
        prs.part.drop_rel(slide_id.rId)
        ids.remove(slide_id)


def layouts_by_name(prs: PresentationType) -> dict[str, SlideLayout]:
    return {layout.name: layout for layout in prs.slide_layouts}


def describe_layouts(path: Path) -> list[str]:
    """One line per placeholder: the layout name, idx, type, position, and prompt text."""
    lines = []
    for layout in Presentation(str(path)).slide_layouts:
        lines.append(f"{layout.name!r}")
        for ph in layout.placeholders:
            fmt = ph.placeholder_format
            prompt = ph.text_frame.text.replace("\n", " / ")[:50] if ph.has_text_frame else ""
            lines.append(
                f"  idx {fmt.idx:2d} {fmt.type!s:14s} "
                f"at ({Emu(ph.left).inches:.2f}, {Emu(ph.top).inches:.2f}) "
                f"size ({Emu(ph.width).inches:.2f} x {Emu(ph.height).inches:.2f}) prompt={prompt!r}"
            )
    return lines


def set_text(shape, value: object) -> None:  # type: ignore[no-untyped-def]
    frame = shape.text_frame
    items: list[tuple[str, int]] = []

    def walk(entries: list[object], level: int) -> None:
        for entry in entries:
            if isinstance(entry, list):
                walk(entry, level + 1)
            else:
                items.append((str(entry), level))

    if isinstance(value, list):
        walk(value, 0)
    else:
        items = [(line, 0) for line in str(value).split("\n")]
    frame.text = items[0][0]
    frame.paragraphs[0].level = items[0][1]
    for text, level in items[1:]:
        paragraph = frame.add_paragraph()
        paragraph.text = text
        paragraph.level = level


def fit_picture(picture, box: tuple[int, int, int, int]) -> None:  # type: ignore[no-untyped-def]
    """Undo the placeholder crop and scale the picture to fit inside the box, centered."""
    left, top, width, height = box
    picture.crop_left = picture.crop_right = picture.crop_top = picture.crop_bottom = 0.0
    image_w, image_h = picture.image.size
    scale = min(width / image_w, height / image_h)
    picture.width, picture.height = int(image_w * scale), int(image_h * scale)
    picture.left = left + (width - picture.width) // 2
    picture.top = top + (height - picture.height) // 2


def fill_slide(slide: Slide, spec: dict[str, object], build: Path, where: str) -> None:
    fill = {int(k): v for k, v in (spec.get("fill") or {}).items()}  # type: ignore[attr-defined]
    available = {ph.placeholder_format.idx: ph for ph in slide.placeholders}
    unknown = sorted(set(fill) - set(available))
    if unknown:
        raise DeckError(
            f"{where}: placeholders {unknown} not in layout; available {sorted(available)}"
        )
    for idx, ph in available.items():
        if idx not in fill:
            ph._element.getparent().remove(ph._element)
            continue
        value = fill[idx]
        if isinstance(value, dict) and "image" in value:
            image = build / str(value["image"])
            if not image.exists():
                raise DeckError(f"{where}: image {value['image']} does not exist")
            if not hasattr(ph, "insert_picture"):
                raise DeckError(f"{where}: placeholder {idx} is not a picture placeholder")
            box = (ph.left, ph.top, ph.width, ph.height)
            picture = ph.insert_picture(str(image))
            if value.get("fit", "contain") == "contain":
                fit_picture(picture, box)
        else:
            if value in ("", None, []):
                raise DeckError(
                    f"{where}: placeholder {idx} is empty; leave it out of fill instead"
                )
            set_text(ph, value)


def body_box(prs: PresentationType, slide: Slide) -> tuple[int, int, int, int]:
    title = slide.shapes.title
    top = (title.top + title.height + Inches(0.3)) if title is not None else MARGIN
    return MARGIN, top, prs.slide_width - 2 * MARGIN, prs.slide_height - top - MARGIN


def add_table(prs: PresentationType, slide: Slide, spec: dict[str, object], where: str) -> None:
    columns = [str(c) for c in spec["columns"]]  # type: ignore[attr-defined]
    rows = [[str(c) for c in row] for row in spec["rows"]]  # type: ignore[attr-defined]
    if any(len(row) != len(columns) for row in rows):
        raise DeckError(f"{where}: each table row needs {len(columns)} cells")
    left, top, width, height = (
        (Inches(v) for v in spec["box"]) if "box" in spec else body_box(prs, slide)
    )  # type: ignore[attr-defined]
    row_height = Pt(int(spec.get("font_size", 14)) * 2.1)  # type: ignore[attr-defined]
    shape = slide.shapes.add_table(
        len(rows) + 1, len(columns), left, top, width, min(height, row_height * (len(rows) + 1))
    )
    table = shape.table
    for c, text in enumerate(columns):
        table.cell(0, c).text = text
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            table.cell(r, c).text = text
    size = Pt(int(spec.get("font_size", 14)))  # type: ignore[attr-defined]
    for r in range(len(rows) + 1):
        for c in range(len(columns)):
            for paragraph in table.cell(r, c).text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = size


def leftover_text(prs: PresentationType) -> list[str]:
    problems = []
    for number, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            if shape.has_text_frame and any(marker in shape.text_frame.text for marker in LEFTOVER):
                problems.append(
                    f"slide {number}: leftover template text {shape.text_frame.text[:40]!r}"
                )
    return problems


def deck_text(prs: PresentationType) -> str:
    """All slide and note text, for the style and forbidden-string checks."""
    parts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
            if shape.has_table:
                parts.extend(cell.text for row in shape.table.rows for cell in row.cells)
        if slide.has_notes_slide:
            parts.append(slide.notes_slide.notes_text_frame.text)
    return "\n".join(parts)


def build_deck(manifest: Manifest, target: Target, build: Path) -> list[Path]:
    assert target.template is not None
    template = template_path(target.template)
    before = digest(template)
    spec = yaml.safe_load((build / target.source).read_text()) or {}
    work = build / f"{target.name}.pptx"
    shutil.copy2(template, work)
    prs = Presentation(str(work))
    remove_all_slides(prs)
    layouts = layouts_by_name(prs)
    for number, slide_spec in enumerate(spec.get("slides", []), start=1):
        where = f"{target.name} slide {number}"
        name = slide_spec.get("layout")
        if name not in layouts:
            raise DeckError(f"{where}: layout {name!r} is not in {template.name}")
        layout = layouts[name]
        if not list(layout.placeholders) and not slide_spec.get("fallback_reason"):
            raise DeckError(f"{where}: layout {name!r} has no placeholders; give a fallback_reason")
        slide = prs.slides.add_slide(layout)
        fill_slide(slide, slide_spec, build, where)
        if "table" in slide_spec:
            add_table(prs, slide, slide_spec["table"], where)
        if slide_spec.get("notes"):
            slide.notes_slide.notes_text_frame.text = str(slide_spec["notes"])
    problems = leftover_text(prs)
    if problems:
        raise DeckError("; ".join(problems))
    prs.save(str(work))
    if digest(template) != before:
        raise DeckError(f"the template {template} changed during the build")
    manifest.out_dir.mkdir(exist_ok=True)
    out = manifest.out_dir / f"{target.name}.pptx"
    shutil.copy2(work, out)
    return [out]

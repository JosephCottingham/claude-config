---
name: pptx-builder
description: >
  Build a PowerPoint deck from one of the branded templates in
  templates/powerpoint/ using python-pptx. Picks a template from the manifest,
  reuses its existing slide layouts instead of building new ones, populates
  placeholders with real content, and saves a new file without mutating the
  template. Use when user says "build a deck", "make a PowerPoint", "create
  slides for", "turn this into a presentation", or asks for a .pptx output.
---

# PPTX Builder

## Overview

Build a new PowerPoint deck by starting from an existing branded template in `templates/powerpoint/` (symlinked to `.claude/templates/powerpoint/` in a consuming project) and populating its existing slide layouts. Never build a deck from a blank `Presentation()` when a suitable template exists. The value of these templates is the theme, master, and named layouts; throwing that away and building generic slides defeats the purpose.

## Decks in a Document Source Directory

If the deck belongs to a piece of work with a document source directory (a directory with a `doc.yaml`, see the `documents` skill), do not write a one-off python-pptx script. Add a `pptx` target, write `src/deck.yaml`, and run `doc.py build`. The engine (`skills/documents/scripts/doclib/slides.py`) enforces the hard rules below, fills the numbers from the shared facts, and rebuilds the same deck on every run. Read `skills/documents/references/presentation.md` for the `deck.yaml` format. The manual workflow below stays for one-off decks.

## Hard Rules

1. **Apply the writing-style skill** for any prose that goes on a slide (titles, body text, speaker notes): no banned AI-tell words, no em dashes, concrete claims over vague ones.
2. **Start from a template.** Read `.claude/templates/powerpoint/README.md`, pick the template whose theme and layout set best match the request, and open that file with `python-pptx`. Ask the user if more than one template is a plausible fit and the choice isn't obvious.
3. **Never mutate the template in place.** Copy the template file to the output path first, then open and edit the copy. The file in `templates/powerpoint/` must be unchanged after the skill runs.
4. **Reuse existing layouts.** Match each slide's content to one of the template's named layouts (see the manifest for the layout list) and add slides via that layout. Do not create new layouts or fall back to a blank layout unless the template genuinely has no suitable one, and say so if that happens.
5. **No new dependency in this repo.** This repo has no `pyproject.toml`. Invoke `python-pptx` per-use rather than adding it as a project dependency: `uv run --with python-pptx python path/to/script.py`.
6. **Keep template fonts and colors.** Don't override the theme's fonts or color scheme on text you add. Let placeholders inherit their layout's formatting.
7. **No leftover placeholder content.** Every placeholder you touch should end with real content or be removed. Don't ship a deck with "Click to add text" still visible.

## Workflow

### 1. Pick a template

Read the manifest at `.claude/templates/powerpoint/README.md`. Match the user's request (audience, branding, use case) against each entry's theme and recommended use case. If nothing fits well, say so instead of forcing a mismatched template.

### 2. Inspect the template's layouts

```python
from pptx import Presentation

prs = Presentation("templates/powerpoint/aws-summit-speaker-template.pptx")
for i, layout in enumerate(prs.slide_layouts):
    print(i, layout.name)
```

Cross-reference layout names against the manifest so you pick, for example, `1_Section divider` for a section break and `Title and Bulleted Content` for a standard content slide, not a generic index guess.

### 3. Copy the template to the output path

```python
import shutil

shutil.copy("templates/powerpoint/aws-summit-speaker-template.pptx", "output/my-deck.pptx")
prs = Presentation("output/my-deck.pptx")
```

Work on `output/my-deck.pptx` from here on. The original template is never opened for writing.

### 4. Plan the slide-to-layout mapping

Before writing content, outline each slide as a `(layout_name, content)` pair. Share this outline with the user before populating if the deck has more than roughly 10 slides, unless they've asked you to go straight to a full draft.

### 5. Add and populate slides

```python
layout = next(l for l in prs.slide_layouts if l.name == "Title and Bulleted Content")
slide = prs.slides.add_slide(layout)

for shape in slide.placeholders:
    print(shape.placeholder_format.idx, shape.placeholder_format.type, shape.name)
```

Inspect `placeholder_format.idx` and `.type` for each layout before assuming which placeholder is the title versus body versus image. Layout placeholder indices are not consistent across layouts in the same template; don't hardcode `idx=1` as "the body" without checking.

Set text via the placeholder's text frame, not by replacing the shape:

```python
slide.placeholders[0].text = "Session title here"
body = slide.placeholders[1].text_frame
body.text = "First bullet"
for line in ["Second bullet", "Third bullet"]:
    p = body.add_paragraph()
    p.text = line
```

For image placeholders, use `placeholder.insert_picture(path)` rather than adding a new free-floating picture shape, so the image inherits the layout's position and crop.

### 6. Handle example slides as reference, not content

If the template ships with populated example slides (check the manifest's example-slide count), treat them as a style reference for formatting and tone, not as slides to ship. Delete example slides from the output unless the user explicitly wants to keep and edit one of them.

To remove a slide by index:

```python
xml_slides = prs.slides._sldIdLst
slides = list(xml_slides)
xml_slides.remove(slides[index])
```

### 7. Save and self-review

Save to the output path, then verify:
- Slide count matches the planned outline.
- No placeholder still contains template boilerplate text ("Click to add text," "Lorem ipsum," etc.).
- Every slide uses a layout that exists in the template's manifest list, not a generic fallback.
- The original template file in `templates/powerpoint/` is unchanged (diff file size/mtime if unsure).

## Process

1. Read the user's request: audience, purpose, rough slide count, any content or outline already provided.
2. Pick the template from the manifest. State which one and why.
3. Copy it to the output path.
4. Inspect its layouts and build the slide-to-layout outline.
5. Share the outline for feedback on decks longer than ~10 slides.
6. Populate slides using the existing layouts and placeholders.
7. Remove unused example slides.
8. Save, self-review against the checklist above, and report the output path and slide count to the user.

## Revisions

- When the user asks to change a slide, edit that slide's placeholders directly. Don't rebuild the deck.
- If the user asks for a different template after slides already exist, rebuild from the new template rather than trying to re-theme the existing file; `python-pptx` cannot cleanly swap a theme on an existing presentation.
- If the user asks to add a template to the manifest, follow the "Adding a New Template" steps in `templates/powerpoint/README.md`.

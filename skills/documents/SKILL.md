---
name: documents
description: >
  Build and check documents from a source directory: research papers (LaTeX,
  ACL), white papers, project overviews, reports (PDF and DOCX), slide decks
  (PPTX from templates/powerpoint/), blog posts, and LinkedIn posts. One
  source directory per piece of work holds the sources, the assets (figures,
  screenshots, external files with provenance), the document-specific build
  code, and every output, so all formats share the same checked numbers. Use
  when the user says "write a paper", "white paper", "project overview",
  "report", "make a deck for these results", "performance review slides",
  "blog post about this work", "LinkedIn post about this", "add a figure",
  "add a screenshot", or "rebuild the PDF".
---

# Documents

## Overview

Every document lives in a **source directory**: a directory with a `doc.yaml`. It can build several **targets** (a paper, a report, a deck, a blog post, a LinkedIn post) from the same facts, figures, and assets. The shared code is `scripts/doc.py`; never write an ad hoc build script, and never keep document build code in `scratch/`.

```
docs/documents/<slug>/    standalone documents      docs/research/<project>/   research projects
docs/assets/              repo-level assets that no single document owns

<source dir>/
  doc.yaml       metadata, uses, steps, checks, targets      out/        final outputs (tracked)
  src/           *.md, *.tex, deck.yaml, references.bib      out/BUILD.json  input hashes of the outputs
  assets/        figures/ screenshots/ external/ data/ SOURCES.yaml
  build/         facts.py, figures.py, checks (tracked)      .cache/     ignored work files
```

Read `references/structure.md` for the full layout, the `doc.yaml` schema, and the asset rules.

## Hard Rules

1. **Apply the writing-style skill** to all prose, with the overrides of the document type (see the type references below). Chat replies keep the style of the project instructions.
2. **Numbers come from facts.** Every result number is a `{{fact:key}}` placeholder filled from `build/facts.json`, which `build/facts.py` writes from the primary artifacts. A number that only a document holds uses `Facts.doc`, which proves that the text occurs in the source. Read `references/numbers.md`.
3. **One owner per asset; reference, never copy.** Another document lists the asset under `uses:` and writes `uses/<alias>.<ext>`. Record each screenshot and external file in its owner's `SOURCES.yaml` (`doc.py asset add`).
4. **Decks follow the pptx-builder rules.** The pptx engine enforces them: template copy, named layouts, no leftover placeholder text, no example slides. Read `references/presentation.md`.
5. **Build, check, and look.** A document is done only when `doc.py check` reports 0 errors and you have looked at every page or slide image from `doc.py qa`. The checks do not see layout problems.
6. **External claims get the fact-check skill.** Facts cover our own numbers; a statistic from another source needs a cited URL and a fact-check pass.

## Commands

Run from the repo root. In a consuming repo the script is at `.claude/skills/documents/scripts/doc.py`.

| Command | What it does |
|---|---|
| `uv run <doc.py> new <kind> <dir> --title "..."` | Create a source directory. Kinds: `article`, `acl-paper`, `deck`, `post`, `research-project`. |
| `uv run <doc.py> build <dir> [--target t] [--skip-steps] [--force]` | Run the `steps`, fill the placeholders, and write the outputs and `out/BUILD.json`. A target whose inputs did not change is skipped, because PDF, DOCX, and PPTX files embed a build time and would change in git on every rebuild; `--force` rebuilds it. |
| `uv run <doc.py> check <dir> [--target t]` | Check facts, placeholders, assets, provenance, images, citations, forbidden strings, page limits, style, word limits, stale outputs, and the `checks` commands. |
| `uv run <doc.py> qa <dir> [--target t]` | Write page and slide images to `.cache/qa/<target>/`. Read each image. |
| `uv run <doc.py> asset add <dir> <file> --kind screenshot --source "..." [--tool ...] [--note ...] [--repo]` | Copy a screenshot or external file and record its provenance. |
| `uv run <doc.py> layouts <template.pptx>` | List the layouts and placeholder indices of a PowerPoint template. |

`steps` and `checks` run in the repo environment, so `build/facts.py` can import the repo's packages. `doc.py` puts its `scripts/` directory on `PYTHONPATH`, so those scripts can `from doclib.facts import Facts, num` and `from doclib.style import apply, save`.

## Workflow

1. **Pick or create the source directory.** If the work already has one (for example a research project), add a target to it instead of a new directory, so that the numbers stay shared.
2. **Read the type reference:** `research-paper.md`, `white-paper.md`, `project-overview.md`, `presentation.md`, or `posts.md`.
3. **Collect the facts.** Write `build/facts.py` against the primary artifacts. Prefer a computed fact over a document fact, and a document fact over a literal number.
4. **Make the figures and tables** with `build/figures.py` and `doclib.style` (`references/figures-and-tables.md`). Curate screenshots with `doc.py asset add`.
5. **Write the source** with placeholders. For posts, use the writer skill (`aws-blog-writer`, `linkedin-writer`).
6. **Build, check, and QA.** Fix every error. Review every warning: a conditional banned word is a warning because a script cannot judge its context.
7. **Review.** Use the reviewer skill for posts (`aws-blog-reviewer`, `linkedin-reviewer`). For papers, check each reference against its source.
8. **Commit** the sources, `build/`, `assets/`, `build/facts.json`, and `out/` together, so that `out/BUILD.json` matches.

## References

- `references/structure.md`: the source directory, `doc.yaml`, asset scope and provenance, build directories.
- `references/numbers.md`: facts, placeholders, document facts, and the strict checks.
- `references/figures-and-tables.md`: the figure style, tables from data, screenshots and their capture.
- `references/research-paper.md`: venues, anonymity, page limits, references, pre-registration, and the paper overrides of writing-style.
- `references/white-paper.md`: layered audience, the executive summary, and the structure.
- `references/project-overview.md`: overview and onboarding documents.
- `references/presentation.md`: `deck.yaml`, layouts, and results and review decks.
- `references/posts.md`: blog and LinkedIn targets with the writer and reviewer skills.

## Tools

`doc.py` declares its Python dependencies inline (PEP 723), so `uv run` installs them. The toolkit tests run from the claude-config root: `uv run --with pytest --with matplotlib --with pyyaml --with python-pptx --with pypandoc_binary pytest tests/skills/documents`. It also needs Tectonic (LaTeX and PDF), `poppler-utils` (`pdftotext`, `pdftoppm`), and LibreOffice (`soffice`, for DOCX and PPTX page images). `scripts/ec2-bootstrap.sh` installs them.

# Pandoc Templates

Styles for the `pandoc` engine of the `documents` skill (`skills/documents/scripts/doc.py`).

## Manifest

### `header.tex`

- **Used for:** every PDF that the pandoc engine writes (passed with `--include-in-header`).
- **Contents:** `booktabs` tables, small bold captions, and figure placement `htbp`.
- **Change it** for house-wide PDF style only. A single document sets its own options in the YAML front matter of its source (for example `geometry`, `fontsize`, `header-includes`).

### `reference.docx`

- **Source:** the default reference document of pandoc 3.9 (`pandoc -o reference.docx --print-default-data-file reference.docx`).
- **Added:** 2026-10-20
- **Used for:** every DOCX that the pandoc engine writes (passed with `--reference-doc`). Pandoc copies its styles (fonts, headings, tables, captions), not its content.
- **Change it:** open it in Word, edit the styles (Heading 1, Body Text, Table, Caption, and so on), and save it under the same name. Keep the style names, because pandoc maps to them.

## Adding a New Template

1. Add the file with a hyphen-case name.
2. Add a manifest entry: source, date, what it is used for, and how to change it.
3. Reference it from `doc.yaml` only if the engine supports a per-target override; otherwise replace the default and note the change here.

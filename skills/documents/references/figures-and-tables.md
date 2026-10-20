# Figures, Tables, and Screenshots

## Figures

Make every chart in `build/figures.py` with `doclib.style`, from the same data as the facts. Never draw a chart by hand or paste one from a notebook.

```python
import matplotlib.pyplot as plt

from doclib.style import BLUE, GRAY, ORANGE, MARK, apply, figure_dir, save

apply()
fig, ax = plt.subplots(figsize=(3.4, 2.4))  # one column of a two-column paper
ax.plot(xs, ys, color=BLUE, marker="D", label="Policy", **MARK)
ax.plot(xs, base, color=GRAY, marker="s", label="wait-k", **MARK)
ax.legend(loc="lower right", fontsize=6.5)
save(fig, figure_dir(__file__) / "frontier")  # assets/figures/frontier.pdf and .png
```

- **Color by job.** Categorical slots in fixed order: `BLUE`, `ORANGE`, `AQUA` (they validate on all pairs). `GRAY` is for a reference or baseline series. A fourth series needs a validated palette and a second encoding (markers, labels), or fewer series. Run the dataviz validator for any new palette.
- **The same entity keeps its color** in every figure of a document (for example, the main method is always blue).
- **Every series has its own marker**, so the figure reads in grayscale and for color-blind readers. Add direct labels for up to four series.
- **One y-axis.** Never two scales on one chart.
- **Sizes:** 3.4 in wide for a paper column, 7.0 in for a full page width, about 10 in by 5 in for a slide.
- **`save` writes PDF and PNG.** LaTeX uses the PDF; pandoc, decks, and posts use the PNG. The PDF has no creation date, so a rebuild with the same data gives the same file.
- **Look at each figure** after each change: label collisions, clipped text, and overlapping markers are layout errors that no check finds.

## Tables

- **Generate tables from the facts or the result files** in a build step when they have more than a few cells. For LaTeX, write the `tabular` body to a file in `src/` and `\input` it; for Markdown, write a pipe table.
- **Short tables can live in the source** with a placeholder in each cell.
- **Column widths in pandoc** follow the dashes of the separator line (`|:----|---:|`) when a row is long. Use them to stop wrapping in narrow columns.
- **Numbers align right**, labels left. Keep the same digits in a column.
- **In a deck**, keep a table to about six rows and four columns, or use a figure.

## Screenshots

Screenshots of an app show what a system does. Curate them like data:

1. **Capture** with the `ui-reviewer` agent or the `chrome-devtools` MCP server for a web app (a fixed viewport, for example 1440 by 900), or with the OS tool for other apps. Use realistic but non-sensitive data.
2. **Crop and redact** before you add the file: no personal data, no secrets, no internal account IDs or hostnames.
3. **Add it** with `doc.py asset add <dir> <file> --kind screenshot --source "<URL and app state>" --tool "<how>" --note "<crop, redaction>"`. Use `--repo` for a screenshot that several documents use.
4. **Retake, do not edit,** when the UI changes. Update the `captured` date.

External images (logos, photos, third-party diagrams) go to `external/` with `--kind external` and a `--license`.

## Diagrams

Draw architecture and flow diagrams in code (matplotlib boxes and arrows, or another tool whose source is in `build/`), so that a change of a component name is a one-line edit. A diagram that several documents use belongs in `docs/assets/`, with its code in `docs/assets/build/`.

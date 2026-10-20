# Presentations (PPTX)

The `pptx` engine builds a deck from `src/deck.yaml` and a template in `templates/powerpoint/`. It enforces the hard rules of the `pptx-builder` skill, so the deck stays editable and on brand:

1. It copies the template and edits only the copy; it fails if the template file changes.
2. Each slide names one of the template's layouts; an unknown name is an error. A layout with no placeholders needs a `fallback_reason`.
3. It fills placeholders by `idx` and removes each placeholder that a slide does not fill. Text keeps the theme fonts and colors.
4. It removes all example slides of the template, with their parts.
5. It fails on leftover template text ("Click to add", "Lorem ipsum") and on an empty fill.

## deck.yaml

```yaml
slides:
  - layout: "Session Title - 1"
    fill:
      0: "Live speech translation for UN meetings"
      10: "R&D REVIEW 2026"
      12: "Joseph Cottingham"
  - layout: "Title and Bulleted Content"
    fill:
      0: "UN terms are now correct in most sentences"
      12:
        - "Term match on real UN text"            # level 0: lead text
        - ["{{fact:lora.unpc.term_base}} before the adapter", "{{fact:lora.unpc.term_lora}} after it"]   # level 1: bullets
    notes: "Measured on 500 UNPC sentences."
  - layout: "Title and image"
    fill:
      0: "The policy beats wait-k at the same latency"
      12: {image: uses/frontier.png, fit: contain}   # contain: no crop; cover: fill and crop
  - layout: "Title only"
    fill: {0: "Cost per sentence"}
    table:
      columns: [Method, Translations, Term match]
      rows: [["Local agreement", "{{fact:calls.la}}", "0.518"], ["Policy", "{{fact:calls.p2}}", "0.556"]]
      font_size: 16                                  # optional; box: [left, top, width, height] in inches
```

- **Find the layouts and indices** with `doc.py layouts <template>`. Indices differ between layouts of the same template; never guess.
- **A string** fills one paragraph per line; **a list** fills paragraphs, and a nested list goes one level deeper.
- **Figures:** use the PNG from `assets/figures/` or `uses/`, with `fit: contain` (the default), so that a chart is never cropped.
- **Tables** go on a "Title only" slide below the title. Keep them small; a figure is often better.
- **Speaker notes** carry the detail and the source of each number.

## Templates

Read `templates/powerpoint/README.md` and pick the template that fits the audience. Notes for the AWS Summit template (`aws-summit-speaker-template.pptx`):

- Body text level 0 is lead text without a bullet; the bullets are level 1. Nest the bullet list under a lead line.
- A title fits about 30 characters on one line. On `Title and image` and on table slides the content starts close under the title, so a longer title runs into the figure or the table. Keep those titles to one line, and put the detail in the notes.
- Useful layouts: `Session Title - 1` (title, idx 0; label, idx 10; speaker, idx 12 and 13), `Agenda`, `1_Section divider`, `Title and Bulleted Content` (body idx 12), `Title and image` (picture idx 12), `Title, content, and image`, `Title and 2 column`, `Title and 3 points`, `Quote_Mono`, `Title only`, `6_Thank you`.
- A deck from this template is several MB, because the layouts carry their media.

## Results and review decks

- **One message per slide**, written as the slide title ("The policy keeps 0.071 COMET above wait-k"), not a topic ("Results").
- **Lead with the outcome**, then the evidence, then the method, then the next steps.
- **Every number from the facts**, and the same digits as the paper and the white paper.
- **For a performance review:** what you built, the measured result of each item, what changed for users or the team, a negative result and its lesson, and the next steps. About 8 to 12 slides.

## QA

Run `doc.py qa <dir> --target deck` and read each slide image: text overflow, a figure too small to read, a title that wraps to three lines. Then open the deck in PowerPoint once to confirm that the text is editable.

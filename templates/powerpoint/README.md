# PowerPoint Templates

Reusable `.pptx` theme decks. Each file is a starting point for a new deck, not a
finished presentation. Keep the master slide and layouts intact; copy the file,
then populate content into the existing layouts rather than building new ones
from scratch.

The `pptx-builder` skill reads this manifest to pick a template and knows how
to populate one. In a consuming project this directory is symlinked to
`.claude/templates/powerpoint/`.

## Manifest

### `aws-summit-speaker-template.pptx`

- **Source:** AWS Summit 2026 speaker template (original filename
  `aws_summit26_speaker_template_12092025_847fdbbe.pptx`)
- **Added:** 2026-10-20
- **Theme:** AWS Squid Ink (`#232F3E`) background, white/`#E8E8E8` text, accent
  gradient (`#00D6C7` teal, `#007DFF` blue, `#E433FF`/`#952EFF` purple,
  `#AB0071` magenta)
- **Slide masters:** 1
- **Slide layouts:** 46 (named layouts, not generic "Layout 1" placeholders).
  Notable ones: `1_Walk In_Event Title`, `Session Title - 1/2/3`,
  `1_Section divider`/`2_Section divider`/`3_Section divider`, `Agenda`,
  `Title and Bulleted Content`, `Title and image`, `Title and code image`,
  `Title and code text`, `Full image`, `Quote_Color`, `Quote_Mono`,
  `4_Thank you & QR code`, `Launch_Announce`, `Launch_Features`, `1_Blank`.
- **Example slides:** 70 (populated examples of most layouts, useful as
  reference when matching content to a layout)
- **Recommended use case:** AWS-branded conference talks, internal tech
  talks, or any deck that should read as an AWS Summit session.
- **Text levels:** in the body placeholders, level 0 is lead text without a
  bullet (18 pt), and the bullets start at level 1. Nest a bullet list under a
  lead line. `doc.py layouts aws-summit-speaker-template.pptx` lists the
  placeholder indices of each layout.

## Adding a New Template

1. Drop the `.pptx` file into this directory using a hyphen-case filename.
2. Add a manifest entry above with: source, date added, theme colors (pull
   from `ppt/theme/theme1.xml`), slide master/layout/example-slide counts, a
   few notable named layouts, and the recommended use case.
3. If the file replaces or supersedes an older template, note that in the
   entry and leave the old one in place unless asked to remove it.

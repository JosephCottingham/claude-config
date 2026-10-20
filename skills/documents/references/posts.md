# Blog Posts and LinkedIn Posts

A post about a piece of work is one more target of its source directory, so it uses the same facts and figures as the paper, the white paper, and the deck.

## Targets

```yaml
targets:
  blog:
    engine: markdown              # out/blog/post.md and out/blog/images/
    source: src/blog.md
    style: writing-style
    limits: {words: [100, 2400]}  # set the maximum from the post type of aws-blog-writer
  linkedin:
    engine: text                  # out/linkedin.txt, plain text
    source: src/linkedin.md
    style: writing-style
    limits: {words: [80, 200]}    # the linkedin-writer limits
```

Start from `doc.py new post <dir>`, or add the targets to an existing source directory.

## Who does what

| Step | Tool |
|---|---|
| Write the blog post | the `aws-blog-writer` skill (post type, structure, AWS naming, word limit) |
| Write the LinkedIn post | the `linkedin-writer` skill (hook, single-sentence lines, 80 to 200 words) |
| Fill the numbers | `{{fact:key}}` placeholders from `build/facts.json` |
| Deterministic checks | `doc.py check`: tier-1 banned words, filler phrases, dashes, word limits, placeholders, images, and for `text` no Markdown markup |
| Score the draft | the `aws-blog-reviewer` or `linkedin-reviewer` skill |
| Verify outside claims | the `fact-check` skill, for each statistic that cites another source |

The checks do not judge the hook, the voice, or the structure; the reviewer skills do.

## Rules

- **The text engine fails on Markdown markup** (headings, bullets, bold, code), because LinkedIn shows it raw. Hashtags at the end are fine.
- **Images:** put them in `assets/` (or `uses:`); the markdown engine copies each one to `out/blog/images/` and rewrites the paths.
- **Before you publish:** check the confidentiality of the numbers, and for research under anonymous review, the venue's rules on posts about the work.
- **The build never publishes.** Posting is a manual step by the author.

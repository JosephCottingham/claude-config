# Research Papers

## Setup

- Create the project with `doc.py new research-project docs/research/<project>`. It holds the paper, a long report, a deck, and `research-plan.md`.
- A venue paper uses `engine: latex` and the venue template (`template: acl` for *ACL venues and IWSLT). A long technical report with no page limit uses `engine: pandoc`. Both read the same facts and figures.
- Set `style: {base: writing-style, allow: [numeric-range-dash]}`: ranges like "1–20" and "AL 3–6" are standard in papers.

## Before the first experiment

1. Write the hypotheses and their success criteria in `research-plan.md`, with the test, the metric, and the threshold.
2. Log every later change in the deviation log: the date, the change, the reason, and what results were known at the time. A change made after a result is post hoc; the paper says so.
3. Keep the pre-registered verdict in the paper even when a post hoc analysis tells a better story. Report both.

## Writing-style overrides for papers

The writing-style skill applies, with these changes:

- **State the limits.** A `Limitations` section is required at most venues. Name the data, the language pairs, the metrics that can favor the method, the power of small test sets, and the post hoc choices.
- **Claims in proportion to the evidence.** "Holds", "partly holds", and "fails" per hypothesis; a difference comes with its test (p-value, interval, seeds). Hedging is correct where the evidence is weak; it is wrong as a reflex.
- **Report negative results** in the main text with the same care as the positive ones.
- **Both sides are allowed** in related work and in the discussion of alternatives; take a position in the conclusion.
- **"Thus" and "paradigm"** are acceptable in their precise senses (a logical step, a defined term); the check reports them as warnings for review.

## Anonymity (review copies)

- `\usepackage[review]{acl}` and `\author{Anonymous submission}`.
- List the repo name, product names, internal identifiers (ADR numbers, ticket IDs), and author names under `forbidden:`. `doc check` searches every output.
- Cite your own prior work in the third person.
- No acknowledgments, no links to the repo. Check the venue's policy on preprints and on posts about the work before you write a blog or LinkedIn post (see `posts.md`).

## Page limits

Set `body_pages: {max: 8, end_marker: "Limitations"}` (the limit of the venue; the marker is the first heading after the body). `doc check` fails when the marker falls after the limit. Use free space only for content that supports a claim: an extra table of the cost, a qualitative example, the analysis of where the method works. Move detail to the appendix, which usually has no limit.

## References

1. Keep one `src/references.bib`.
2. Check each entry against its source page (ACL Anthology, arXiv, the publisher): authors, year, venue, and the claim that you cite. Record the result in the project notes.
3. Name baselines exactly. If your implementation differs from the cited method, say "after the idea of X", not "X".
4. `doc check` fails on a `\cite` key that is not in the `.bib` file.

## Tables and figures

- The main results table compares at equal latency or equal cost, with the test of each difference.
- Every number in a table comes from the facts, or a document-specific check compares each cell with its key (see `numbers.md`).
- Render the PDF pages (`doc.py qa`) and look for overfull tables, floats far from their text, and clipped labels.

## Before submission

- Read the call for papers: the deadline, the page limit, the template version, the anonymity and the limitations rules.
- Replace the template files in `templates/latex/<venue>/` if the venue published a new version.
- `doc.py check` with 0 errors, then read every page image.

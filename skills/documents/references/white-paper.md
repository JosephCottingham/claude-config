# White Papers and Contribution Summaries

A white paper explains a body of work to readers who did not do it: leadership, a review panel, peer teams. Use it for end-of-year summaries, project close-outs, and proposals.

## Setup

- `doc.py new article docs/documents/<slug>`; set `outputs: [pdf, docx, md]` (DOCX for reviewers who edit in Word).
- Add a `deck` target for the same work when there will be a presentation, and a `linkedin` target if the work is public. They share the facts.

## Ask before writing

- **Audience:** leadership, technical peers, or both in layers.
- **Length:** a page budget (8 to 12 pages is common).
- **Voice and authorship:** whose name goes on it, first person or neutral, and whether to mention how the work was done (tools, team).
- **Confidentiality:** what must not appear (account IDs, customer names, unreleased results).

## Structure (layered: leadership reads page 1, peers read the rest)

1. **Executive summary (one page).** What was built, five or six results with one number each, where the artifacts are, and the next steps.
2. **The problem and the goals.** Why the work matters, the requirements, and what success means.
3. **One section per workstream:** what was done, the key decision, the result with its number, and what it enables.
4. **Negative results and stopped work.** What was tried, why it stopped, and what it taught. Reviewers trust a document that reports them.
5. **Engineering practice:** tests, decision records, how errors were found and fixed.
6. **Lessons**, then **next steps** with concrete items.
7. **Appendices:** a timeline, an index of decisions (ADRs), an artifact index, and a glossary for non-specialists.

## Writing-style overrides

- Lead each section with the result, then the method.
- Define each technical term on first use, or put it in the glossary.
- One number per claim, from the facts; give the comparison point ("from 0.518 to 0.750", not "a large gain").
- Name what is not done (an untested deployment, a feature that exists only in research code).

## Sources of truth

Before you write, inventory the repo: the decision records, the dataset docs, the result files, the research folders, and the git history (dates, milestones). Where two docs disagree, take the number from the primary artifact and note the disagreement for the author.

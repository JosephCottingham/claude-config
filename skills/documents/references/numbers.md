# Numbers: Facts, Placeholders, and Checks

Wrong numbers are the most common and the most damaging error in a document. Docs that summarize other docs drift: in one project, about 20 numbers disagreed between the ADRs, the eval report, and the plan. The rule is simple: **every result number comes from a primary artifact, through one file.**

## The facts file

`build/facts.py` writes `build/facts.json`: `{key: {"text": display text, "source": path}}`.

```python
from doclib.facts import Facts, num

facts = Facts.for_script(__file__)

# Computed fact: read the primary artifact (result JSON, replay results, a log, git).
summary = json.loads(Path("data/models/lora/unpc_eval_summary.json").read_text())
facts.put(
    "lora.unpc.term",
    num(summary["lora_term_match_rate"]),
    "data/models/lora/unpc_eval_summary.json",
)

# Document fact: only a document holds the value. `found` must occur verbatim in it.
facts.doc("lat.asr", "320 ms", "docs/adr/007-latency.md", found="**320ms**")

facts.save()
```

- **Prefer computed facts.** A document fact is acceptable for a measurement that only an ADR records (a latency, a WER). `doc check` repeats the `found` test, so an edit of the ADR shows up.
- **Store the display text**, already formatted: `num(v, 3)`, `num(v, 3, sign=True)` for differences, ranges as text ("+0.016 to +0.021"). Format in one place, so that the paper, the deck, and the post show the same digits.
- **Compute ranges and means in the script**, not by hand: for example the min and max over seeds.
- **The source path** is relative to the repo root; for computed facts it documents where the value came from.

## Placeholders

Write `{{fact:key}}` in any source (Markdown, LaTeX, deck YAML, posts). An unknown key fails the build and the check. The `fact:` prefix keeps placeholders apart from LaTeX and BibTeX braces.

A document may also keep literal numbers (an existing paper with hundreds of table cells, for example). Then add a document-specific check that compares each table cell with its own key, and list it under `checks:`. A check that accepts a number when *any* value matches is too weak: it passed a rounding error (+0.004 for 0.00348) because another value had the same digits. Test each check once on a copy with one changed cell, and confirm that it fails.

## What `doc check` verifies

- every placeholder resolves; every document fact still occurs in its source;
- `out/BUILD.json` matches the current inputs (sources, assets, `uses`, template), so no output is stale;
- the `checks:` commands pass.

## External claims

A statistic from outside the repo (a market number, a published result) is not a fact of ours. Cite the URL in the text and run the `fact-check` skill. For papers, check each reference (authors, year, venue, and the claim you cite) against its source page, and record the result. One project found four wrong attributions this way, including two baselines with the wrong names.

## Rounding and claims

- Round once, in the facts script. Never round a rounded value again in the text.
- A difference needs its test: state the p-value or the interval, or say that it is not tested.
- Do not compare numbers from different test sets or different operating points in one sentence.

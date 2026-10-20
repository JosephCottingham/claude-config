# Project Overviews and Onboarding Documents

A project overview tells a new engineer or a stakeholder what a repo does, how it fits together, and how to run it. It is shorter than a white paper and focuses on the system, not on the results.

## Setup

- `doc.py new article docs/documents/<slug>-overview`; `outputs: [pdf, md]`. The `md` output reads on GitHub and can serve as the basis of the README.
- Use the repo-level architecture diagram from `docs/assets/` through `uses:`, so that the overview, the white paper, and the decks show the same diagram.

## Structure

1. **What it is** in two or three sentences, and who uses it.
2. **Architecture:** the diagram, then one paragraph per component (its job, its main dependency, where its code lives).
3. **Data flow:** one request or job from input to output.
4. **How to run it:** the commands for a local run, the tests, and a deployment, each copied from a working shell session.
5. **Where to find things:** packages, configuration, data, decision records, documents.
6. **Status and known gaps:** what works, what is experimental, what is missing.

## Writing-style overrides

- Commands, paths, and identifiers stay exact, in code formatting.
- Prefer a table for "where to find things" and for the component list.
- Keep it current: add a `checks:` command that fails when a documented path no longer exists, if the overview lists many paths.

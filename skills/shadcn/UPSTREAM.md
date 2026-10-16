# Upstream

This skill is a copy of the official shadcn/ui skill. Do not edit the copied files. Put project rules in `skills/b2b-ui/`.

- Source: https://github.com/shadcn-ui/ui/tree/af983e842ab31ed26da30ba4d9a418772150dff0/skills/shadcn
- Commit: `af983e842ab31ed26da30ba4d9a418772150dff0`
- License: MIT (see `LICENSE.md`)
- Left out: `agents/openai.yml` (Codex only), `assets/*.png` (logos), `evals/` (upstream tests). No skill file references them.

## Monorepo note

At a monorepo root, the `npx shadcn@latest info --json` context block returns `monorepo_root`. Use `npx shadcn@latest info --json -c packages/<app>`.

## Update

1. Pick a new commit on `shadcn-ui/ui` `main`.
2. Download `skills/shadcn/` at that commit.
3. Replace the files here. Keep `UPSTREAM.md` and `LICENSE.md`, and leave out the files listed above.
4. Update the commit in this file.
5. Run `python3 skills/skill-creator/scripts/quick_validate.py skills/shadcn`.

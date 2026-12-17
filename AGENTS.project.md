## This repository

This repository is the source of the shared agent config.

- `CLAUDE.md` and `AGENTS.md` are generated. Do not edit them.
- Edit the files in `rules/` or `AGENTS.project.md`. Then run `uv run scripts/sync.py`.
- Run the tests with `uv run pytest`. Tests that need `tectonic` skip when it is missing.
- Run `uv run pre-commit run --all-files` before you finish. A hook checks that the generated files are current.
- Pin every MCP server in `mcp.json` to a version or a commit. A test enforces this.

# 001: Share one config between Claude Code and Codex

## Context

Only Claude Code read this repository. Codex reads `AGENTS.md`, skills in `.agents/skills`, and MCP servers
from `.codex/config.toml`. We want one set of skills, MCP servers and rules for both tools. Pi and OpenCode
can follow later.

## Decision

- The rules have one source: `rules/shared.md` plus a small file for each tool.
- `code-agents sync` runs `scripts/sync.py` of the pinned submodule. The script generates `CLAUDE.md` and
  `AGENTS.md` in the project, links the skills, and converts `.mcp.json` to one block in
  `.codex/config.toml`.
- The sync previews each change, warns about hand edits, and asks before it writes.
- Generated files are real files that the project commits. A pre-commit hook and a CI step run
  `sync.py --check`.
- Codex starts MCP servers in the folder where the session starts, and it forwards few environment
  variables. The generated block wraps each command so that it starts in the Git root, and it forwards the AWS
  variables.
- Every MCP server is pinned to a version or a commit.

## Consequences

- A project must run a sync after it updates the submodule. `code-agents check` and the hook find a stale file.
- `AGENTS.md` has the 32 KiB Codex limit, and the sync stops above it.
- Pi and OpenCode read `AGENTS.md`, so they would also see the Codex notes. Add their own files when they join.
- Agents in `agents/` stay Claude only. Codex has no equal of the permissions in `settings.json`.
- Tested end to end with a local Git remote: `init`, `check`, `update`, `status`, and a Codex session that lists
  all nine servers. A test of Claude Code on a synced project is not done yet.

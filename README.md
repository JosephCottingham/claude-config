# claude-config

Shared agent config for Claude Code and Codex: skills, agents, MCP servers and behavior rules. A project
adds this repository as the git submodule `.claude-shared`. The `code-agents` command links the pieces into
place and writes the instruction files.

## Install

Install the command once on each machine:

```bash
uv tool install git+https://github.com/JosephCottingham/claude-config
uv tool update-shell
```

On a new EC2 instance, `scripts/ec2-bootstrap.sh` installs Claude Code, the AWS profile for Bedrock,
`code-agents` and the document tools.

Run `code-agents doctor` to see which tools are missing.

## Use it in a project

Run the commands in the project, or give a path. The command uses the Git root of the path.

| Command | Action |
|---|---|
| `code-agents init [path]` | Add the submodule, then sync |
| `code-agents sync [path]` | Make the links and write the generated files |
| `code-agents check [path]` | Show the pending changes. Write nothing. Exit 1 if any. |
| `code-agents update [path]` | Move the submodule to the newest commit, then sync |
| `code-agents status [paths...]` | Show the pinned commit of each project and how far behind it is |
| `code-agents doctor` | List missing tools |

`init`, `sync` and `update` show every change and warn about hand edits. They ask before they write. Use
`--yes` to skip the question and `--diff` to see the full text changes.

Without the command, a project can run `uv run .claude-shared/scripts/sync.py` (for example in CI).

### What the sync writes in the project

| File | Source | Type |
|---|---|---|
| `CLAUDE.md` | `rules/shared.md`, `rules/claude.md`, `AGENTS.project.md` | Generated. Commit it. |
| `AGENTS.md` | `rules/shared.md`, `rules/codex.md`, `AGENTS.project.md` | Generated. Commit it. |
| `.codex/config.toml` | `.mcp.json` | One generated block. Your own text stays. |
| `.agents/skills`, `.claude/skills`, `.claude/agents`, `.claude/templates`, `.claude/sops`, `.claude/settings.json`, `.mcp.json` | This repository | Links |

`AGENTS.project.md` is the project's own rules. The project owns it and it is optional. Put rules for one
developer in `CLAUDE.local.md` at the project root (Claude Code reads it, Git can ignore it).

Run a sync after you change `AGENTS.project.md` or the submodule. A change inside a linked folder, such as a
skill, needs no sync. Codex reads `.codex/config.toml` only for a trusted project. Trust the project when
Codex asks.

To stop old files, add a pre-commit hook that runs `uv run .claude-shared/scripts/sync.py --check`.
`code-agents init` prints the hook.

## Set up the MCP servers

Most servers in `mcp.json` need no setup. Do these steps once on each machine for the two that do.

1. **Perplexity** (API key). Create a key in the Perplexity API portal. Then run this in your own terminal.
   Do not paste a key into a chat.

   ```bash
   mkdir -p ~/.config
   (umask 077; mkdir -p ~/.config; printf 'Perplexity API key: '; read -rs key; echo; printf 'PERPLEXITY_API_KEY=%q\n' "$key" >> ~/.config/agent-secrets.env)
   ```

2. **Consensus** (API key, optional in Claude Code). Without a key, Claude Code searches with reduced
   limits. To use a key, add it to the same file:

   ```bash
   (umask 077; mkdir -p ~/.config; printf 'Consensus API key: '; read -rs key; echo; printf 'CONSENSUS_API_KEY=%q\n' "$key" >> ~/.config/agent-secrets.env)
   ```

   Claude Code reads the file itself. Codex reads the variable from its environment, or from `~/.codex/.env`
   (add the same line there).

See [docs/mcp.md](docs/mcp.md) for the list of servers, the rules for keys, and how to add a server.

## What is in this repository

```
rules/          shared.md, claude.md, codex.md: sources of CLAUDE.md and AGENTS.md
mcp.json        MCP server definitions (see docs/mcp.md)
settings.json   Claude Code permissions that every project gets
skills/         Reusable skills
agents/         Claude Code agent definitions
templates/      Document templates (LaTeX, pandoc, PowerPoint)
sops/           Procedures for the Eval MCP server
scripts/        sync.py (the sync) and ec2-bootstrap.sh
src/code_agents the code-agents command
tests/          Tests for the scripts, the command, mcp.json, and the documents and skill-creator skills
docs/           MCP notes
```

This repository uses its own sync. Its `CLAUDE.md` and `AGENTS.md` are generated from `rules/` and
`AGENTS.project.md`. Its `.claude/settings.json` links to `settings.json`, so work in this repository gets the
same permissions.

## Skills

- `project-design`: ML and data pipeline and web app project scaffolding
- `python-architecture`: align a Python project with the standard architecture
- `skill-creator`: create new skills
- `systems-thinking`: systems dynamics analysis for emergent behavior
- `uv-monorepo`: UV workspace dependency management
- `interview`: ask for the context that changes an architecture, before a plan
- `b2b-ui`: rules and page patterns for dense, calm B2B application UI
- `shadcn`: the official shadcn/ui skill, copied at a pinned commit (see `UPSTREAM.md`)
- `writing-style`, `write-human`: prose style baselines
- `aws-blog-writer`, `aws-blog-reviewer`: write and score AWS style blog posts
- `linkedin-writer`, `linkedin-reviewer`: write and score LinkedIn posts
- `fact-check`: verify statistics against their source URLs
- `pptx-builder`: build a PowerPoint deck from a theme in `templates/powerpoint/`
- `documents`: build and check papers, reports, decks and posts from one source directory (`doc.py`)

## Change this repository

1. Edit `rules/` or `AGENTS.project.md`, then run `uv run scripts/sync.py`.
2. Run `uv run pytest` and `uv run pre-commit run --all-files`.
3. Add a skill: create `skills/<name>/SKILL.md` (see the `skill-creator` skill). Put assets in `assets/` and
   references in `references/`.
4. Push. Each project gets the change when it runs `code-agents update`.

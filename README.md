# claude-config

Centralized Claude Code configuration — skills, agents, MCP servers, and shared behavior rules. Add to any project as a git submodule and symlink the pieces into place.

## Quick Start

```bash
# Link shared config into an existing project:
./scripts/setup.sh /path/to/your-project

# Bootstrap Claude Code on a fresh EC2 instance:
./scripts/ec2-bootstrap.sh
```

`setup.sh` adds `claude-config` as a submodule at `.claude-shared` and creates symlinks for skills, agents, CLAUDE.md, and MCP config.

`ec2-bootstrap.sh` installs Claude Code, configures the AWS profile for Bedrock (EC2 instance metadata credentials), and creates the `claude_setup` source file for environment variables.

## What's Included

```
CLAUDE.md       Shared behavior rules (testing, typing, patterns)
mcp.json        MCP server definitions (AWS docs, Strands, shadcn, threat-modeling)
skills/         Reusable skills
  project-design/     ML/data pipeline + webapp project scaffolding
  skill-creator/      Framework for creating new skills
  systems-thinking/   Systems dynamics analysis for debugging emergent behavior
  uv-monorepo/        UV workspace dependency management reference
  interview/          Interview the user for context that changes architecture before planning
agents/         Custom agent definitions
  aws-cloud-debugger.md   Auto-debug CDK/CloudFormation/CodeBuild failures
```

## How It Works

The setup script:
1. Adds this repo as a git submodule at `.claude-shared`
2. Symlinks `.claude/skills` -> `.claude-shared/skills`
3. Symlinks `.claude/agents` -> `.claude-shared/agents`
4. Symlinks `.claude/CLAUDE.md` -> `.claude-shared/CLAUDE.md`
5. Symlinks `.mcp.json` -> `.claude-shared/mcp.json`

Claude Code reads these symlinks transparently.

## Per-Project Customization

For project-specific rules that extend or override the shared CLAUDE.md, create `.claude/CLAUDE.local.md` in your project. This file is git-ignored and takes precedence over the shared rules.

## Updating Across Projects

When you push changes to this repo, update each consumer:

```bash
cd your-project
git submodule update --remote .claude-shared
git add .claude-shared
git commit -m "chore: update shared claude config"
```

Projects pin to a specific commit of this repo (submodule behavior). Each project explicitly opts into updates — no silent drift.

## MCP Server Notes

The `mcp.json` file defines project-scoped MCP servers. Claude Code expands `${ENV_VAR}` references at load time, so secrets stay out of the committed file. Supply them via your shell environment or `.env`.

Current servers:
- **strands-agents** — Strands Agents SDK documentation
- **aws-docs** — AWS service documentation search
- **aws-iac-docs** — CDK/CloudFormation documentation and validation
- **shadcn** — shadcn/ui component registry (expects `packages/frontend` layout)
- **threat-modeling-mcp-server** — Structured threat modeling workflow

## Adding a New Skill

1. Create `skills/<name>/SKILL.md` (see `skill-creator` skill for guidance)
2. Add any assets in `skills/<name>/assets/` or references in `skills/<name>/references/`
3. Commit and push — all consuming projects get it on next `submodule update`

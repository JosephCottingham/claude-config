# claude-config

Centralized Claude Code configuration — skills, agents, MCP servers, and shared behavior rules. Add to any project as a git submodule and symlink the pieces into place.

## Quick Start

```bash
# Link shared config into an existing project:
./scripts/setup.sh /path/to/your-project

# Bootstrap Claude Code on a fresh EC2 instance:
./scripts/ec2-bootstrap.sh
```

`setup.sh` adds `claude-config` as a submodule at `.claude-shared` and creates symlinks for skills, agents, templates, CLAUDE.md, and MCP config.

`ec2-bootstrap.sh` installs Claude Code, configures the AWS profile for Bedrock (EC2 instance metadata credentials), and creates the `claude_setup` source file for environment variables.

## What's Included

```
CLAUDE.md       Shared behavior rules (testing, typing, patterns)
mcp.json        MCP server definitions
skills/         Reusable skills
  project-design/     ML/data pipeline + webapp project scaffolding
  skill-creator/      Framework for creating new skills
  systems-thinking/   Systems dynamics analysis for debugging emergent behavior
  uv-monorepo/        UV workspace dependency management reference
  interview/          Interview the user for context that changes architecture before planning
  b2b-ui/             Rules and page patterns for dense, calm B2B application UI
  shadcn/             Official shadcn/ui skill, copied at a pinned commit (see UPSTREAM.md)
  writing-style/      Shared prose style baseline: banned AI-tell words, no em dashes, tone, structure
  aws-blog-writer/    Write technical blog posts in the official AWS blog style
  aws-blog-reviewer/  Score AWS blog drafts against a rubric aligned with aws-blog-writer
  linkedin-writer/    Write short, high-engagement LinkedIn posts in an IC engineer's voice
  linkedin-reviewer/  Score LinkedIn drafts against a rubric aligned with linkedin-writer
  fact-check/         Verify statistics in a post by fetching and checking cited source URLs
  pptx-builder/       Build a PowerPoint deck from a templates/powerpoint/ theme using python-pptx
  documents/          Build and check papers, white papers, reports, decks, and posts from one source directory (doc.py)
agents/         Custom agent definitions
  aws-cloud-debugger.md   Auto-debug CDK/CloudFormation/CodeBuild failures
  ui-reviewer.md          Read-only UI review of a running app with chrome-devtools MCP
templates/      Reusable document templates
  powerpoint/         Branded .pptx theme decks (see templates/powerpoint/README.md for the manifest)
  latex/              LaTeX venue templates, for example latex/acl/ (see each README.md)
  pandoc/             header.tex and reference.docx for the pandoc PDF and DOCX outputs
sops/           Standard Operating Procedures consumed by the Eval MCP server
  eval.sop.md         EvalKit SOP for planning, generating, running, and reporting agent evaluations
```

## How It Works

The setup script:
1. Adds this repo as a git submodule at `.claude-shared`
2. Symlinks `.claude/skills` -> `.claude-shared/skills`
3. Symlinks `.claude/agents` -> `.claude-shared/agents`
4. Symlinks `.claude/templates` -> `.claude-shared/templates`
5. Symlinks `.claude/sops` -> `.claude-shared/sops`
6. Symlinks `.claude/CLAUDE.md` -> `.claude-shared/CLAUDE.md`
7. Symlinks `.mcp.json` -> `.claude-shared/mcp.json`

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
- **Eval** — EvalKit SOP server (`strands-agents-sops`), reads SOPs from `.claude/sops` (see `sops/eval.sop.md`)
- **aws-docs** — AWS service documentation search
- **aws-iac-docs** — CDK/CloudFormation documentation and validation
- **shadcn** — shadcn/ui component registry. Runs from the repo root, so it serves every app in a monorepo. It does not see private registries that only an app's `components.json` lists; use `npx shadcn@4.22.0 search -c packages/<app>` for those.
- **chrome-devtools-mcp** — Chrome automation for the `ui-reviewer` agent (screenshots, Lighthouse, console)
- **ash-security** — AWS Automated Security Helper scans
- **threat-modeling-mcp-server** — Structured threat modeling workflow
- **mobilebuildmcp** — Xcode builds and iOS Simulator testing on macOS

Versions are pinned. To update one, change the version in `mcp.json` and test the server in one project first.

### iOS Simulator testing

MobileBuildMCP (formerly XcodeBuildMCP) runs through `npx` at version `2.7.1`.
The server sets `MOBILEBUILDMCP_SENTRY_DISABLED=true` to disable Sentry telemetry.
Tool calls remain subject to Claude Code approval. [Privacy and telemetry](https://www.mobilebuildmcp.com/docs/privacy)

Create `.mobilebuildmcp/config.yaml` in the project root to enable Simulator and UI automation tools.
[MobileBuildMCP configuration](https://www.mobilebuildmcp.com/docs/configuration)

```yaml
schemaVersion: 1
enabledWorkflows:
  - simulator
  - ui-automation
```

For Codex, add this to your `config.toml`.

```toml
[mcp_servers.mobilebuildmcp]
command = "npx"
args = ["-y", "mobilebuildmcp@2.7.1", "mcp"]

[mcp_servers.mobilebuildmcp.env]
MOBILEBUILDMCP_SENTRY_DISABLED = "true"
```

Expo MCP is omitted because its local tools depend on the hosted `https://mcp.expo.dev/mcp` endpoint and an Expo account.
Expo documents no standalone local server. The Free plan covers local Simulator automation within a monthly usage limit.
Local tools require Expo SDK 54 or later, the `expo-mcp` development dependency, and the same Expo account in the CLI.
Start Metro with `EXPO_UNSTABLE_MCP_SERVER=1 npx expo start`.
[Expo MCP setup](https://docs.expo.dev/mcp/) · [Free plan announcement](https://expo.dev/changelog/the-expo-mcp-server-is-now-available-on-the-free-plan) · [Expo pricing](https://expo.dev/pricing)

## Adding a New Skill

1. Create `skills/<name>/SKILL.md` (see `skill-creator` skill for guidance)
2. Add any assets in `skills/<name>/assets/` or references in `skills/<name>/references/`
3. Commit and push — all consuming projects get it on next `submodule update`

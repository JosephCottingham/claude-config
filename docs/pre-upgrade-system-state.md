# Pre-Upgrade System State

Captured: 2026-12-19
Purpose: Document all custom configurations before upgrading Omnigent from v0.15.0.

---

## Software versions

| Tool | Version | Install location |
|------|---------|-----------------|
| Omnigent | 0.15.0 (built 2026-09-22) | `~/.local/share/uv/tools/omnigent/` |
| Claude Code | 2.1.353 | `~/.local/share/claude/versions/2.1.353/` |
| Codex | 0.175.0 | `~/.nvm/versions/node/v22.23.2/lib/node_modules/@openai/codex/` |
| OpenCode | 2.4.3 (`@opencode/cli`) + 1.18.35 (`opencode-ai`) | Global npm packages |
| Hermes | 1.0.7 (updated from 0.23.5 on 2026-12-19) | `~/.hermes/hermes-agent/` |
| Node.js | 22.23.2 | `~/.nvm/versions/node/v22.23.2/` |
| Python | 3.14.7 | System |
| uv | 0.12.18 | System |
| npm | 10.9.8 | Via nvm |
| AWS CDK | 2.1151.0 | Global npm package |

---

## Omnigent configuration

**File:** `~/.omnigent/config.yaml`

```yaml
host:
  host_id: 973fed1ba3f84e1f9dc22738f5af2830
  name: DevEC2Rev2
runner:
  idle_timeout_s: 86400
server: http://internal-Omnige-Alb16-caxlRWB2ux5E-1294394518.us-east-1.elb.amazonaws.com
tui:
  theme: dark
```

**Key details:**
- The `host_id` and `server` URL are essential for reconnecting to the Omnigent backend.
- The `idle_timeout_s` is set to 24 hours (86400 seconds).

---

## Claude Code configuration

### User settings

**File:** `~/.claude/settings.json`

```json
{
  "model": "us.anthropic.claude-sonnet-5-5",
  "extraKnownMarketplaces": {
    "ais-team": {
      "source": {
        "source": "github",
        "repo": "un-fao/ais-claude-plugins"
      }
    }
  },
  "modelSettings": {
    "claude-opus-4-6": {
      "effortLevel": "medium"
    },
    "claude-sonnet-5-5": {
      "effortLevel": "medium"
    }
  },
  "theme": "dark",
  "autoMode": {
    "environment": [
      "### Org-wide",
      "**Organization**: None configured",
      "**Cloud provider(s)**: None configured",
      "**Repository visibility**: Not queryable here",
      "**Secrets management**: aws secretsmanager",
      "**Source control**: The trusted repo only",
      "**Trusted cloud buckets**: fpmis-eval",
      "**Sensitive data locations & audiences**: .env files and secrets-manager paths",
      "### User-specific",
      "**Primary use of Claude Code**: software development",
      "**Trusted repo**: /home/ubuntu/projects/fao"
    ]
  },
  "enabledPlugins": {
    "ais-plugin@ais-team": true
  }
}
```

**What matters:**
- Default model is `us.anthropic.claude-sonnet-5-5`.
- Both opus-4-6 and sonnet-5-5 are set to `effortLevel: "medium"`.
- Custom marketplace `ais-team` points to `un-fao/ais-claude-plugins` on GitHub.
- The `ais-plugin@ais-team` plugin is enabled.
- Auto mode has an org-specific environment block.

### Installed plugins

**File:** `~/.claude/plugins/installed_plugins.json`

The `ais-plugin@ais-team` plugin is installed at three scopes:
- Project scope: `/home/ubuntu/projects/fao/fao-tellus/evaluation`
- User scope (global)
- Project scope: `/home/ubuntu/projects/fao`

All three point to the same cached version: commit `90d4fb4e51ba`.

### Skills

**File:** `~/.claude/skills/hf-cli` (symlink to `~/.agents/skills/hf-cli`)

This is the only user-level skill. All project skills live in the repos.

### Project-level settings

These repos have their own `.claude/settings.json`:
- HS-One-augment
- un-translate
- DHS-CBP-Unissant
- QuickGen-LLM-Eval
- custom-wakeword-model-migrate
- custom-wakeword-model-app-frontend
- HS-One
- custom-wakeword-model-restructure
- uhg-claims
- custom-wakeword-model-sagemaker

These repos have their own `.claude-shared/mcp.json`:
- un-translate
- STT-TTS-Model-Eval
- HS-One
- uhg-claims
- omnigent
- custom-wakeword-model
- project-notes
- Speech-To-Speech-Exploration

---

## Codex configuration

**File:** `~/.codex/config.toml`

```toml
model_provider = "amazon-bedrock"
model = "openai.gpt-6.2-sol"

[model_providers.amazon-bedrock.aws]
profile = "ec2"
region = "us-east-1"

[tui]
screen_reader_detection_done = true

[projects."/home/ubuntu/projects/fdx-ps-synthetic-data-generation"]
trust_level = "trusted"
```

**What matters:**
- Codex uses **Amazon Bedrock** as its model provider. This is a built-in Codex feature, not a patch.
- The model `openai.gpt-6.2-sol` runs through Bedrock cross-model inference.
- Authentication uses the `ec2` AWS profile (instance metadata credentials).
- No code changes were made to the Codex CLI binary. The npm package is stock v0.175.0.

---

## OpenCode configuration

**File:** `~/.config/opencode/opencode.jsonc`

```json
{
  "$schema": "https://opencode.ai/config.json"
}
```

No custom configuration. The default schema only.

**Other OpenCode paths:**
- `~/.local/share/opencode/` — data directory
- `~/.local/state/opencode/` — state directory
- `~/.cache/opencode/` — cache directory

---

## Hermes configuration

**File:** `~/.hermes/config.yaml` — Default configuration (config version 59). No custom settings.

**Wrapper script:** `~/.local/bin/hermes`
```sh
#!/bin/sh
exec /home/ubuntu/.hermes/hermes-agent/.hermes/bin/hermes "$@"
```

**Other files in `~/.hermes/`:**
- `auth.json` — authentication tokens
- `channel_directory.json` — channel registry
- `config.yaml` — CLI configuration (default)
- `gateway_state.json` — gateway state
- `models_dev_cache.json` — model discovery cache
- `provider_models_cache.json` — provider model cache
- `spawn-ledger.json` — spawn tracking
- `state.db` — session/message database

---

## AWS configuration

**File:** `~/.aws/config`

```ini
[profile ec2]
credential_source = Ec2InstanceMetadata
region = us-east-1
output = json
```

Additional profiles exist (`FAO-AWS-AISOLUTIONS-DEV`, `FAO-AWS-TELLUS-DEV`) with temporary session credentials. These are ephemeral STS tokens that expire and need to be refreshed.

**The `ec2` profile is the important one.** It uses the EC2 instance metadata service for credentials. This is what Codex uses for Bedrock access.

---

## Shared MCP servers

**File:** `/home/ubuntu/projects/claude-config/mcp.json`

9 servers, all pinned to a version or commit:

| Server | Package | Version/Commit |
|--------|---------|----------------|
| strands-agents | `strands-agents-mcp-server` | 0.4.0 |
| Eval | `strands-agents-sops` | 1.1.4 |
| aws-docs | `awslabs.aws-documentation-mcp-server` | 1.2.3 |
| aws-iac-docs | `awslabs.aws-iac-mcp-server` | 1.0.26 |
| shadcn | `shadcn` | 4.22.0 |
| threat-modeling | `threat-modeling-mcp-server` | commit `13e7135` |
| ash-security | `automated-security-helper` | v3.5.8 |
| chrome-devtools-mcp | `chrome-devtools-mcp` | 1.11.0 |
| mobilebuildmcp | `mobilebuildmcp` | 2.7.1 |

---

## Code changes made to get agents working

**None.** No source code patches were applied to any agent CLI binary.

| Agent | Code changes? | How it works |
|-------|---------------|-------------|
| Claude Code | No | Stock binary. Uses Anthropic API via Bedrock (configured in `settings.json`). |
| Codex | No | Stock npm package. Bedrock is a built-in provider. Set via `config.toml`. |
| OpenCode | No | Stock npm package. Default config. Database was corrupted and deleted (auto-recreated). |
| Hermes | No | Stock git install. Updated from v0.23.5 to v1.0.7 on 2026-12-19. |

---

## Known issues before upgrade

| Issue | Status | Details |
|-------|--------|---------|
| OpenCode model routing | Workaround | Omnigent passes `claude-opus-4-6` but OpenCode rejects it. Must pass `args.model: "opencode/big-pickle"` explicitly. |
| OpenCode database corruption | Fixed | Deleted `opencode.db` (backed up). OpenCode recreated it on next launch. |
| Hermes message delivery | Broken | Omnigent harness cannot deliver messages to hermes. The TUI launches but never receives the task. Same failure on v0.23.5 and v1.0.7. |
| Hermes version | Updated | Upgraded from v0.23.5 to v1.0.7 on 2026-12-19. Did not fix the delivery issue. |

---

## Restore procedure (if upgrade breaks something)

1. **Omnigent config** — Verify `~/.omnigent/config.yaml` still has the correct `host_id` and `server` URL.
2. **Codex Bedrock** — Verify `~/.codex/config.toml` still has `model_provider = "amazon-bedrock"` with the `ec2` profile.
3. **Claude Code settings** — Verify `~/.claude/settings.json` still has the model, plugin, and marketplace settings.
4. **OpenCode** — If the database is corrupted again, delete `~/.local/share/opencode/opencode.db` and let it recreate.
5. **Hermes** — Re-test message delivery after the upgrade. If still broken, the Omnigent harness may need a newer version to match hermes v1.0.7.
6. **MCP servers** — Verify `mcp.json` was not modified. Run `uv run pytest tests/shared_config/test_mcp_json.py` to confirm.
7. **AWS credentials** — The `ec2` profile uses instance metadata. No action needed. Temporary STS tokens in other profiles expire and need manual refresh.

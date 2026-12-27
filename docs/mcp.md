# MCP servers

`mcp.json` defines the MCP servers for every project that uses this repository. Claude Code reads it
through the `.mcp.json` link. `code-agents sync` converts it to a `[mcp_servers]` block in the
`.codex/config.toml` of the project, for Codex.

## Rules

- Every server that downloads code has a version or a commit. A test (`tests/shared_config/test_mcp_json.py`)
  enforces this.
- To update a server, change its version in `mcp.json`. Test the server in one project first.
- A server is `stdio` (a local command) or `http` (a `url` only). The sync stops on any other type or on a key
  that it does not know.
- A project can use the form `"X": "${X}"` in `env`. Codex then gets the variable from the shell.
- Codex forwards only `AWS_PROFILE`, `AWS_REGION` and `AWS_DEFAULT_REGION` to every server. The sync adds them.
- The sync starts each Codex server in the Git root of the project, as Claude Code does.

## Servers

- **strands-agents**: Strands Agents SDK documentation.
- **Eval**: EvalKit SOP server (`strands-agents-sops`). It reads the SOPs from `.claude/sops`
  (see `sops/eval.sop.md`).
- **aws-docs**: AWS service documentation search.
- **aws-iac-docs**: CDK and CloudFormation documentation and validation.
- **shadcn**: shadcn/ui component registry. It runs from the repository root, so it serves every app in a
  monorepo. It does not see private registries that only the `components.json` of an app lists. For those,
  use `npx shadcn@4.22.0 search -c packages/<app>`.
- **chrome-devtools-mcp**: Chrome automation for the `ui-reviewer` agent (screenshots, Lighthouse, console).
- **ash-security**: AWS Automated Security Helper scans.
- **threat-modeling-mcp-server**: structured threat modeling workflow. It has no release tags, so `mcp.json`
  pins a commit.
- **mobilebuildmcp**: Xcode builds, iOS Simulator testing, and app control on a real iPhone, on macOS.
- **mobile-mcp**: screenshots, element lists and taps on a real iPhone. It needs a helper app on the phone (see
  the `ios-testing` skill). `mcp.json` turns off its telemetry.
- **consensus**: scientific literature search. It is a remote HTTP server. It sends your
  key only if `CONSENSUS_API_KEY` is set.
- **perplexity**: web search and research. It reads its key from `~/.config/agent-secrets.env` (see API keys). Each call can cost money.

## API keys

Never write a key in `mcp.json` or in a chat. Set keys with `code-agents keys`, in your own terminal. The
command saves them in `~/.config/agent-secrets.env`, outside every repository, and only you can read it.

The command of the `perplexity` server and the `headersHelper` of `consensus` read this file. The sync writes
the helper to the Codex config as `http_headers_helper`, so both tools read the same file. Your shell does not
need the keys.

Without a key, Perplexity does not work, and Consensus searches with reduced limits.

An agent that runs commands as you can still read the file. Use a separate key for agents.

## Add a server

1. Add the entry to `mcp.json`.
   - A local server: `"type": "stdio"` with `command` and `args`. Pin the package, for example `name@1.2.3`.
   - A remote server: `"type": "http"` with `url`. It accepts no `headers`. For an optional key, add
     a `headersHelper` command, as the `consensus` entry does.
2. If the server needs a key, do not put it in `env`. Load `~/.config/agent-secrets.env` in the command, as
   the `perplexity` entry does. Export only the variable that the server needs.
3. Add the server to the list above. If a new user must do a step for it, add the step to the README.
4. Run `uv run pytest`. The tests check the version pin and convert every server for Codex.
5. Do not add a server to `settings.json` if it can write, run code, or cost money. Claude Code then asks
   before each use.
6. Push. Each project gets the server when it runs `code-agents update`.

## Problems

- **A server does not show in this repository.** This repository has no `.mcp.json` link. Add the server to
  your user config for work here (`claude mcp add-json --scope user <name> '<json from mcp.json>'`).
- **A server does not show in a project.** Run `code-agents status` there, then `code-agents update`. In
  Codex, also trust the project.
- **Perplexity does not connect.** Check that `~/.config/agent-secrets.env` exists and has the line
  `PERPLEXITY_API_KEY=...`. Then start a new session.

## iOS testing

MobileBuildMCP (formerly XcodeBuildMCP) runs through `npx` at version `2.7.1`. The server sets
`MOBILEBUILDMCP_SENTRY_DISABLED=true` to disable Sentry telemetry. Tool calls stay subject to the approval of
your agent tool. [Privacy and telemetry](https://www.mobilebuildmcp.com/docs/privacy)

Create `.mobilebuildmcp/config.yaml` in the project root to enable the Simulator, UI automation and
real device tools.
[MobileBuildMCP configuration](https://www.mobilebuildmcp.com/docs/configuration)

```yaml
schemaVersion: 1
enabledWorkflows:
  - simulator
  - ui-automation
  - device
```

The UI automation tools work only on the Simulator. For the screen of a real iPhone, use `mobile-mcp`. The
`ios-testing` skill has the setup, the limits and the rules that protect the data on the phone.

Expo MCP is not in `mcp.json`. Its local tools depend on the hosted `https://mcp.expo.dev/mcp` endpoint and an
Expo account. Expo documents no standalone local server. The Free plan covers local Simulator automation
within a monthly usage limit. Local tools need Expo SDK 54 or later, the `expo-mcp` development dependency,
and the same Expo account in the CLI. Start Metro with `EXPO_UNSTABLE_MCP_SERVER=1 npx expo start`.
[Expo MCP setup](https://docs.expo.dev/mcp/) · [Free plan announcement](https://expo.dev/changelog/the-expo-mcp-server-is-now-available-on-the-free-plan) · [Expo pricing](https://expo.dev/pricing)

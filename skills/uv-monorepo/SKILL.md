---
name: uv-monorepo
description: >
  Reference guide for managing Python dependencies in a UV monorepo. Use this skill
  whenever working on UV workspace setup, handling conflicting Python dependencies
  across subdirectories or script collections, configuring tool.uv.conflicts, choosing
  between shared vs isolated virtual environments, or troubleshooting UV resolution
  failures in a multi-project repo. Trigger on any mention of UV workspaces, monorepo
  deps, conflicting extras, isolated UV projects, or questions like "how do I structure
  my scripts directory with UV".
---

# UV Monorepo Dependency Management

Three strategies for managing Python dependencies across a monorepo with UV.
Choose based on whether your subdirectory deps are compatible, conflicting-but-optional,
or truly isolated.

---

## Quick Decision Guide

| Situation | Use |
|---|---|
| All subdirs have compatible deps | UV Workspaces |
| Same root pkg, optional backends that conflict | Conflicting Extras |
| Subdirs need different versions of same package | Isolated Projects |
| Mix of compatible and conflicting subdirs | Hybrid (most common) |

**Decision rules — apply in order:**

1. Can all subdirectory deps resolve together without version conflicts?
   → **Workspaces.** One `.venv`, one `uv.lock`, simplest setup.

2. Do the conflicting deps represent optional "flavors" (e.g. torch vs jax)
   you'd *never install simultaneously*?
   → **Conflicting extras.** One env, declared mutual exclusion.

3. Do scripts need genuinely different environments — or have hard version
   conflicts you can't reconcile?
   → **Isolated projects.** Each subdir owns its own `.venv` and `uv.lock`.

4. Mix of the above?
   → **Hybrid.** Workspace for compatible dirs, isolated for conflicting ones.
   This is the recommended default for large script collections.

---

## Strategy 1 — UV Workspaces

### When to use
- Subdirectory deps are compatible (no conflicting version requirements)
- You want a single `.venv` and `uv.lock` at the root
- Scripts share common dependencies (faster installs, less disk)
- You want `uv run --package <name>` ergonomics across the repo

### Repo structure

```
my-repo/
  pyproject.toml      ← workspace root
  uv.lock             ← single shared lock file
  .venv/              ← single shared environment
  scripts/
    scraper/
      pyproject.toml  ← workspace member
    analyzer/
      pyproject.toml  ← workspace member
```

### Root `pyproject.toml`

```toml
[project]
name = "my-repo"
version = "0.1.0"
requires-python = ">=3.11"

[tool.uv.workspace]
members = ["scripts/*"]          # glob, or list explicitly:
# members = ["scripts/scraper", "scripts/analyzer"]
```

### Member `pyproject.toml` (minimal)

```toml
[project]
name = "scraper"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["httpx>=0.27", "beautifulsoup4>=4.12"]
```

### Key commands

```bash
uv sync                           # resolve + install all workspace members
uv add httpx --package scraper    # add a dep to one specific member
uv run --package scraper main.py  # run in a member's context
uv run --directory scripts/scraper python main.py  # equivalent alternative
```

### Critical constraint

All workspace members share **one resolved dependency graph**. If `scraper`
needs `pandas==1.5` and `analyzer` needs `pandas==2.0`, the workspace will
fail to resolve entirely. Move conflicting members to isolated projects.

---

## Strategy 2 — Conflicting Extras (`tool.uv.conflicts`)

### When to use
- Your root package supports multiple optional backends (e.g. PyTorch vs JAX)
- The conflicting deps are optional — you'd never install both at once
- You want a single lock file that tracks all variants
- CI/CD needs to test different "flavors" of the same package

### What it does

UV resolves each conflicting group **independently** and tracks both in
`uv.lock`, but raises an error if you try to install two conflicting extras
simultaneously. This is *not* two separate environments — it's one environment
with declared mutual exclusion.

### `pyproject.toml`

```toml
[project]
name = "my-ml-tool"
version = "0.1.0"
requires-python = ">=3.11"

[project.optional-dependencies]
eval      = ["torch>=2.0", "transformers>=4.30"]
optimizer = ["jax>=0.4", "flax>=0.7"]    # conflicts with torch
shared    = ["numpy>=1.26", "scipy>=1.11"] # no conflict, installs freely

[tool.uv]
conflicts = [
  [
    { extra = "eval" },
    { extra = "optimizer" },
  ],
]
```

### Key commands

```bash
uv sync --extra eval               # installs torch + transformers (not jax)
uv sync --extra optimizer          # installs jax + flax (not torch)
uv sync --extra shared             # no conflict, installs freely
uv sync --extra eval --extra optimizer  # ERROR: UV refuses this
```

### In CI (e.g. GitHub Actions matrix)

```yaml
strategy:
  matrix:
    backend: [eval, optimizer]
steps:
  - run: uv sync --extra ${{ matrix.backend }}
```

### Key limitations

- Still **one shared environment** — just time-sliced by which extra is active
- Cannot have both conflicting extras installed in the same `.venv`
- Best for library-style packages with swappable backends, not for scripts
  that need to run concurrently with different deps

---

## Strategy 3 — Isolated Projects

### When to use
- Subdir has hard version conflicts with workspace members
- Scripts need genuinely different package versions
- Full isolation is required (no risk of dep bleed between scripts)
- A legacy tool pinned to old versions

### Repo structure

```
my-repo/
  pyproject.toml        ← workspace root (does NOT include legacy_tool)
  uv.lock               ← workspace lock (workspace members only)
  .venv/                ← shared workspace env
  scripts/
    api_client/         ← workspace member ✓
    data_pipeline/      ← workspace member ✓
    legacy_tool/        ← isolated project — NOT a workspace member
      pyproject.toml
      uv.lock           ← its own lock file
      .venv/            ← its own virtual environment
```

### Exclude from workspace (root `pyproject.toml`)

```toml
[tool.uv.workspace]
members = ["scripts/api_client", "scripts/data_pipeline"]
# legacy_tool is simply not listed — it stays isolated automatically

# Or use a glob + explicit exclusion:
# members = ["scripts/*"]
# exclude = ["scripts/legacy_tool"]
```

Any directory not in `members` is automatically treated as an isolated project.

### Isolated project's own `pyproject.toml`

```toml
[project]
name = "legacy-tool"
version = "0.1.0"
requires-python = ">=3.9"
dependencies = ["pandas==1.5.3", "numpy==1.24.4"]   # pinned old versions
```

### Key commands

```bash
# Initialize and sync the isolated project
cd scripts/legacy_tool && uv sync

# Run without cd-ing in (recommended)
uv run --directory scripts/legacy_tool python main.py
uv run --directory scripts/legacy_tool -- pytest

# Update its lock file independently of the workspace
cd scripts/legacy_tool && uv lock --upgrade
```

---

## Hybrid Pattern (Recommended for Large Monorepos)

Combine strategies based on each subdirectory's needs.

### Example structure

```
my-repo/
  pyproject.toml          ← workspace root
  uv.lock                 ← shared lock (workspace members only)
  .venv/                  ← shared env (workspace members only)
  scripts/
    api_client/           ← workspace member (compatible deps)
    data_pipeline/        ← workspace member (compatible deps)
    ml_eval/              ← workspace member + uses conflicting extras
    legacy_etl/           ← isolated project (pinned old pandas)
    experimental_gpu/     ← isolated project (CUDA version conflicts)
```

### Root `pyproject.toml` for hybrid

```toml
[project]
name = "my-repo"
version = "0.1.0"
requires-python = ">=3.11"

# Optional conflicting backends declared at the workspace root
[project.optional-dependencies]
torch-backend = ["torch>=2.0"]
cpu-backend   = ["numpy>=1.26"]

[tool.uv]
conflicts = [
  [{ extra = "torch-backend" }, { extra = "cpu-backend" }],
]

[tool.uv.workspace]
members = [
  "scripts/api_client",
  "scripts/data_pipeline",
  "scripts/ml_eval",
]
# legacy_etl and experimental_gpu are NOT listed → isolated automatically
```

---

## Common Pitfalls

**Workspace resolution failure**
If `uv sync` errors with a version conflict, a workspace member has a dep that
conflicts with another member. Identify the offending package and either align
versions or move the conflicting member to an isolated project.

**Accidentally including an isolated dir via glob**
If a directory has a `pyproject.toml` and falls under a `members` glob like
`scripts/*`, UV will pull it into the workspace. Use `exclude` to override,
or narrow the glob to explicit paths.

**Conflicting extras ≠ separate environments**
`tool.uv.conflicts` does NOT create separate `.venv` directories. It only
declares that certain optional groups are mutually exclusive in a single env.
If you need two truly independent environments, use isolated projects.

**Lock file ownership**
Workspace members share the root `uv.lock`. Isolated projects each own their
own `uv.lock` inside their directory. Never manually edit either.

**Running an isolated script from the repo root**
Prefer `uv run --directory path/to/project cmd` over `cd`-ing in, so you
can't accidentally inherit the wrong environment from the shell's working
directory.

**Forgetting `requires-python` in member pyproject.toml**
Every workspace member needs a `[project]` table with at minimum `name`,
`version`, and `requires-python`. UV will error without them.

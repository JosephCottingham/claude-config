# Repository Structure Patterns

## Standard Monorepo Layout

```
project-root/
├── .claude/                    # Claude Code configuration
│   ├── CLAUDE.md              # Project-specific instructions
│   └── skills/                # Custom skills
├── config/                     # Configuration: infra, environment, repo usage
│   ├── config.yaml            # Single config file preferred (split only when needed)
│   └── .env                   # Environment variables (gitignored)
├── data/                       # Raw/processed data + system runtime artifacts
│   ├── raw/                   # Raw data files (unmodified from source)
│   ├── processed/             # Cleaned/transformed data
│   └── models/                # Model artifacts (local)
├── packages/                   # Core library code (uv workspace packages)
│   ├── shared/                # Shared utilities across packages
│   ├── <ml-package>/          # ML/AI processing packages
│   ├── <eval-package>/        # Evaluation packages
│   ├── <data-util>/           # Data curation/preprocessing
│   ├── <webapp>/              # Web application packages
│   └── infra/                 # CDK infrastructure
├── scripts/                    # Standalone scripts organized by context (tracked)
│   └── <context>/             # e.g., scripts/data_processing/, scripts/deployment/
├── scratch/                    # Temporary test/experimentation scripts (NOT in git)
├── results/                    # Task output: results/<task_name>/<YYYY-MM-DD_HH-MM-SS>/
├── docs/
│   ├── adr/                   # Architecture Decision Records: <NNN>-<short-desc>.md
│   ├── documents/<slug>/      # Document source directories (documents skill): doc.yaml, src/, assets/, build/, out/
│   ├── research/<project>/    # Research projects: the same layout, plus working notes
│   └── assets/                # Repo-level assets that several documents use (with SOURCES.yaml)
├── pyproject.toml             # Workspace root configuration
├── .gitignore                 # Git ignore patterns
├── .pre-commit-config.yaml    # Pre-commit hooks
└── README.md                  # Project documentation
```

## Package Types and Purposes

### 1. ML/AI Processing Packages
**Purpose:** Core business logic for ML/AI processing, inference, or data extraction

**Characteristics:**
- Contains model inference code or ML pipelines
- May include agent-based processing systems
- Can be deployed to SageMaker, Lambda, or ECS
- Often has a corresponding evaluation package

**Examples:** `extractor`, `ml-inference`, `classifier`, `detector`

### 2. Evaluation Packages
**Purpose:** Generate metrics and assess performance of ML/processing packages

**Characteristics:**
- Depends on the ML package it evaluates
- Includes CLI for running evaluations
- Produces metrics, visualizations, and reports
- Contains ground truth handling and metric calculations

**Naming:** Typically `eval` or `<ml-package>-eval`

**Examples:** `eval`, `extractor-eval`, `model-eval`

### 3. Data Utility Packages
**Purpose:** Data curation, creation, preprocessing, and dataset management

**Characteristics:**
- Includes CLI tools for data operations
- Handles data download, conversion, augmentation
- Creates evaluation and testing datasets
- May interface with S3, databases, or external APIs

**Examples:** `data-util`, `data-pipeline`, `dataset-builder`

### 4. Shared Package
**Purpose:** Common utilities and code used across multiple packages

**Characteristics:**
- No external package dependencies (or minimal)
- Contains common types, utilities, helpers
- May include logging, config loading, or common schemas
- Should be lightweight and focused

**Naming:** Always `shared`

### 5. Infrastructure Package
**Purpose:** AWS CDK infrastructure as code

**Characteristics:**
- Python CDK (or TypeScript if preferred)
- Organized into stacks and constructs
- Reads configuration from `config/` directory
- Deploys all AWS resources

**Naming:** Always `infra`

**Structure:**
```
infra/
├── app.py                     # CDK app entry point
├── cdk.json                   # CDK configuration
├── pyproject.toml            # Package config
├── src/infra/
│   ├── __init__.py
│   ├── config.py             # Config loading from config/
│   ├── constructs/           # Reusable CDK constructs
│   │   ├── __init__.py
│   │   ├── api_gateway.py
│   │   ├── lambda_function.py
│   │   ├── sagemaker_endpoint.py
│   │   └── ...
│   └── stacks/               # CDK stack definitions
│       ├── __init__.py
│       ├── compute_stack.py
│       ├── data_stack.py
│       ├── ml_stack.py
│       └── ...
└── tests/
    └── infra/
```

### 6. Web Application Packages
**Purpose:** Frontend or full-stack web applications

**Characteristics:**
- Next.js + React + Tailwind + shadcn/ui
- May include backend API (FastAPI) or be frontend-only
- Communicates with other packages via APIs
- Deployed to Vercel, Amplify, or ECS

**Examples:** `webapp`, `dashboard`, `admin-portal`

**Structure (Next.js):**
```
webapp/
├── package.json
├── next.config.js
├── tailwind.config.ts
├── components.json           # shadcn/ui config
├── src/
│   ├── app/                  # Next.js App Router
│   ├── components/           # React components
│   │   └── ui/              # shadcn/ui components
│   ├── lib/                  # Utilities
│   └── styles/               # Global styles
└── public/                   # Static assets
```

## Directory Conventions

### packages/
Core library code. Importable modules organized as uv workspace packages.
- Each package has its own `pyproject.toml`, `src/`, and `tests/`
- Code here is meant to be imported, tested, and maintained long-term
- This is the production codebase

### scripts/
Standalone scripts that are NOT part of any package. Organized by context in subdirectories:
- `scripts/<context>/*.py` or `*.sh`
- Examples: `scripts/data_processing/`, `scripts/deployment/`, `scripts/migration/`
- These are tracked in git and maintained, but don't export importable modules
- Use for CLI tools, automation, one-time migrations, or operational tasks that don't belong in a package

### scratch/
Temporary test/experimentation scripts. NOT tracked in git.
- One-off test or experimentation scripts that are discarded after use
- NOT committed because they could lead to confusion in the future -- these are quick tests and experiments, not maintained code
- Add `scratch/` to .gitignore
- Use for: quick validation, testing ideas before implementation, data exploration during development

### data/
Raw and processed data + artifacts required for the system to run:
- `raw/` - Raw input data (unmodified from source)
- `processed/` - Cleaned/transformed data ready for consumption
- `models/` - Model weights/artifacts (usually .gitignored)
- `evaluation/` - Evaluation datasets and ground truth
- Git tracking is configurable: small reference data may be tracked, large datasets should be .gitignored

### config/
Configuration files for infrastructure, environment, and repo usage:
- Prefer a single `config.yaml` file (split into multiple files only when complexity demands it)
- Also holds `.env` for environment variables (gitignored)
- Covers: infrastructure settings, model configs, environment-specific values, repo usage settings
- Always tracked in git (except .env)

### results/
Structured output from tasks such as evaluations, experiments, and processing runs:
- Well-structured paths indicating the task and timestamp: `results/<task_name>/<YYYY-MM-DD_HH-MM-SS>/`
- Examples: `results/eval_dns_classifier/2026-05-15_14-30-00/metrics.json`
- Contains metrics, reports, artifacts, and logs from specific runs
- Git tracking is configurable: summaries may be tracked, large outputs should be .gitignored

### docs/documents/, docs/research/, docs/assets/
Document source directories, built with the `documents` skill (`doc.py`). Each holds `doc.yaml`, `src/`, `assets/` (with `SOURCES.yaml` provenance), `build/` (facts, figures, checks), and the tracked outputs in `out/`. `docs/assets/` holds assets that no single document owns. The ignored work files are in `.cache/`. Never keep document build code in `scratch/`.

### docs/adr/
Architecture Decision Records. Concise documents capturing meaningful design decisions.
- Format: `docs/adr/<NNN>-<short-desc>.md` (e.g., `001-use-zeek-conn-for-beaconing.md`)
- Only written AFTER testing and confirming E2E working of a solution
- The decision must be meaningful -- do not write ADRs for trivial choices
- Always tracked in git

**ADR template:**
```markdown
# <NNN>. <Title>

**Status:** Accepted
**Date:** YYYY-MM-DD

## Context

What is the problem or decision that needed to be made?

## Decision

What was decided and why?

## Consequences

What are the trade-offs or implications?
```

## Package Dependencies

### Workspace Dependencies
Packages can depend on other packages in the monorepo:

```toml
[project]
dependencies = [
    "shared",           # Workspace package
    "extractor",        # Another workspace package
    "boto3>=1.34.0",   # External package
]

[tool.uv.sources]
shared = { workspace = true }
extractor = { workspace = true }
```

### Dependency Guidelines
1. `shared` should have no workspace dependencies
2. ML packages can depend on `shared`
3. Evaluation packages depend on the ML package they evaluate + `shared`
4. Data utility packages usually only depend on `shared`
5. Infrastructure package has no workspace dependencies (just AWS CDK)
6. Avoid circular dependencies

## Workspace Root Configuration

The root `pyproject.toml` defines workspace settings:

```toml
[tool.uv.workspace]
members = ["packages/*"]

[tool.uv]
dev-dependencies = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "pre-commit>=3.5.0",
    "ruff>=0.1.0",
    "mypy>=1.8.0",
]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "W", "F", "I", "B", "C4", "UP"]

[tool.ruff.lint.isort]
known-first-party = ["shared", "extractor", "eval", "data_util"]

[tool.mypy]
python_version = "3.12"
disallow_untyped_defs = true
# ... strict mypy settings

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["--cov=packages", "-v"]
```

## Scaling Considerations

### When to Split Packages
Split a package when:
- It has distinct deployment requirements
- Different teams own different components
- Performance/scaling needs differ significantly
- Separate testing/evaluation is needed

### When to Keep Together
Keep in one package when:
- Components are tightly coupled
- Always deployed together
- Share significant code/logic
- Testing requires both components

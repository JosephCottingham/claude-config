# Repository Structure Patterns

## Standard Monorepo Layout

```
project-root/
├── .claude/                    # Claude Code configuration
│   ├── CLAUDE.md              # Project-specific instructions
│   └── skills/                # Custom skills
├── config/                     # Static configuration files
│   ├── infra.yaml             # Infrastructure configs per environment
│   └── *.yaml                 # Other configuration files
├── data/                       # Static assets and artifacts
│   ├── raw/                   # Raw data files
│   ├── processed/             # Processed datasets
│   └── models/                # Model artifacts (local)
├── scratch/                    # Temporary test scripts (NOT in git)
│   └── test_*.py              # Quick test/validation scripts
├── packages/                   # Monorepo packages
│   ├── shared/                # Shared utilities across packages
│   ├── <ml-package>/          # ML/AI processing packages
│   ├── <eval-package>/        # Evaluation packages
│   ├── <data-util>/           # Data curation/preprocessing
│   ├── <webapp>/              # Web application packages
│   └── infra/                 # CDK infrastructure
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

### config/
Store environment-specific YAML configuration files:
- `infra.yaml` - Infrastructure configs (instance types, scaling, etc.)
- `model.yaml` - Model configurations
- `api.yaml` - API endpoints and settings

### data/
Store static assets and artifacts (committed or .gitignored):
- `raw/` - Raw input data
- `processed/` - Cleaned/processed data
- `models/` - Model weights/artifacts (usually .gitignored)
- `evaluation/` - Evaluation datasets and ground truth

### scratch/
Temporary test scripts (NEVER committed to git):
- Quick validation scripts
- One-off data exploration
- Testing ideas before implementation
- Add `scratch/` to .gitignore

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

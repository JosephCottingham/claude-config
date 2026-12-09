---
name: project-design
description: Guide Claude through designing and planning scalable ML/data pipeline projects with web applications. This skill should be used when users request help designing a repository structure, setting up a full-stack project, or planning ML/data processing systems with webapps. Trigger phrases include "design a repo for", "help me design a project that will", "set up a full-stack project for", or "create a repository design for".
---

# Project Design

## Overview

This skill guides the design and planning of scalable, manageable ML/data processing projects with web applications. It follows a design-first approach, creating comprehensive design documents and repo structures before scaffolding any code.

**Technology Stack:**
- **Package Management:** uv with pyproject.toml (monorepo)
- **Backend:** FastAPI (in packages/backend/)
- **Frontend:** Next.js + Tailwind + shadcn/ui (in frontend/ directory)
- **Infrastructure:** Python CDK (AWS)
- **ML/AI:** PyTorch, HuggingFace Transformers, AWS Strands Agents for LLM orchestration
- **AWS Services:** Bedrock (PREFERRED for LLMs), SageMaker (custom models), S3, ECS, Lambda
- **Configuration:** Pydantic models (ALWAYS use over bare dicts)
- **Logging:** loguru (PREFERRED over standard logging)
- **Data:** S3, batch processing, hosted pipelines, evaluation systems

## When to Use This Skill

Invoke this skill when users request:
- "Set up a full-stack project with frontend, backend, and infrastructure for [purpose]"
- "Help me design a repo that will do [ML/data task]"
- "We want to create a repository design for [project description]"
- "Design a system for [ML/data processing with webapp]"

**Related skill:** Use `python-architecture` to audit or reshape an existing
codebase against our standard architecture patterns (dependency injection,
layer separation, composition root, repository pattern, classes over loose
functions).

Common project types:
- ML/Data processing pipelines with web interfaces
- Batch processing systems with evaluation frameworks
- Full-stack applications with ML inference
- Data curation/preprocessing systems

## Core Workflow

### Phase 1: Discovery & Requirements

Ask targeted questions to understand the project:

1. **Project Purpose & Goals**
   - What problem does this solve?
   - What are the expected outcomes?
   - Who are the users?

2. **ML/Data Components**
   - What ML models or data processing is required?
   - What are the data sources and volumes?
   - Is this real-time inference, batch processing, or both?
   - Are evaluation metrics needed?

3. **Web Application Requirements**
   - What does the frontend need to display/allow?
   - What API endpoints are needed?
   - Who accesses the application?

4. **Infrastructure & Scaling**
   - What are the performance requirements?
   - Expected request volume / data throughput?
   - Cost constraints (dev vs prod)?
   - AWS region preferences?

5. **Data Pipeline Questions**
   - Where does data come from?
   - What preprocessing is needed?
   - How is data versioned/tracked?
   - Are there evaluation datasets?

**Important:** Ask 3-4 questions at a time. Don't overwhelm the user with all questions at once.

### Phase 2: Design Document Creation

Use the design template from `assets/design-template.md` to create a comprehensive design document covering:

1. **Executive Summary** - Purpose, objectives, expected outcomes
2. **Requirements** - Functional, non-functional, data requirements
3. **Technical Architecture** - System components, data flow, tech stack
4. **Repository Structure** - Package organization with clear purposes
5. **Data Management** - Storage strategy, processing pipeline, versioning
6. **ML/AI Components** - Model architecture, inference pipeline, evaluation
7. **API Design** - REST endpoints with request/response schemas
8. **Infrastructure & Deployment** - AWS services, environments, deployment process
9. **Security & Testing** - Security measures, testing strategy
10. **Monitoring & Development** - Observability, local dev workflow

**Key Principles:**
- Be specific about package purposes and responsibilities
- Define clear integration points between components
- Specify AWS services and scaling strategies
- Include both dev (cost-optimized) and prod configurations
- Document data flows end-to-end

### Phase 3: Repository Structure Planning

Design the monorepo structure based on requirements. Reference `references/repo-structure-patterns.md` for standard layouts.

**Standard Structure:**
```
project-name/
├── .claude/
├── config/                # Configuration: infra, environment, repo usage
│   ├── config.yaml       # Single config file preferred (split only when needed)
│   └── .env              # Environment variables (gitignored)
├── data/                  # Raw and processed data + artifacts required for the system to run
│   ├── raw/
│   └── processed/
├── frontend/              # Next.js (NOT in packages/)
│   ├── src/
│   └── package.json
├── packages/              # Core library code as uv workspace packages (preferred default)
│   ├── shared/           # Common utilities
│   ├── [ml-package]/     # ML/AI processing
│   ├── eval/             # Evaluation (if needed)
│   ├── data-util/        # Data preprocessing (if needed)
│   ├── backend/          # FastAPI backend
│   └── infra/            # CDK infrastructure
├── scripts/               # Standalone scripts (not part of a package), organized by context
│   └── <context>/        # e.g., scripts/data_processing/, scripts/deployment/
├── scratch/               # Temporary test/experimentation scripts (NOT tracked in git)
├── results/               # Structured output: results/<task_name>/<YYYY-MM-DD_HH-MM-SS>/
├── docs/
│   └── adr/              # Architecture Decision Records: <NNN>-<short-desc>.md
└── pyproject.toml
```

**Directory Conventions:**

| Directory | Purpose | Tracked in Git? |
|-----------|---------|-----------------|
| `packages/` | Core library code. Importable modules organized as uv workspace packages. | Yes |
| `scripts/` | Standalone scripts not part of any package. Organized in subdirs by context: `scripts/<context>/*.py`, `*.sh` | Yes |
| `scratch/` | Temporary test/experimentation scripts. One-off tests and experiments -- discarded after use to avoid future confusion. | No |
| `data/` | Raw and processed data + artifacts required for the system to run. | Configurable |
| `config/` | Configuration: prefer single `config.yaml` (split only when needed). Also holds `.env` (gitignored). | Yes (except .env) |
| `results/` | Output of tasks (eval runs, experiments). Well-structured paths with task name and datetime: `results/<task_name>/<YYYY-MM-DD_HH-MM-SS>/` | Configurable |
| `docs/adr/` | Architecture Decision Records. Concise docs written only after E2E confirmation of a meaningful design decision. Format: `<NNN>-<short-desc>.md` | Yes |

**Package Selection Guidelines:**

1. **Always Include:**
   - `shared/` - Common utilities
   - `infra/` - CDK infrastructure

2. **Include for ML/Data Projects:**
   - ML processing package (e.g., `extractor`, `ml-inference`, `classifier`)
   - `eval/` - If model performance evaluation is needed
   - `data-util/` - If data preprocessing/curation is needed

3. **Include for Web Applications:**
   - `frontend/` - If web UI is needed
   - `backend/` - If API layer is needed (between frontend and ML/AWS services)

4. **Avoid Over-Engineering:**
   - Don't create packages "just in case"
   - Combine tightly coupled logic
   - Split only when deployment/team boundaries are clear

### Phase 4: Package Definitions

For each package, specify:

1. **Purpose** - What problem does it solve?
2. **Key Components** - Main modules and their responsibilities
3. **Dependencies** - Which packages it depends on
4. **CLI** - Does it need a command-line interface?
5. **Deployment** - Where/how is it deployed?

Use templates from `assets/pyproject-templates/` as reference:
- `shared.toml` - For shared utilities
- `ml-package.toml` - For ML/AI processing packages
- `eval.toml` - For evaluation packages
- `data-util.toml` - For data utilities
- `backend.toml` - For FastAPI backend
- `infra.toml` - For CDK infrastructure
- `workspace-root.toml` - For root pyproject.toml

Reference `references/package-patterns.md` for detailed package structure patterns.

### Phase 5: Integration & Data Flow Planning

Define how components communicate. Reference `references/integration-patterns.md`.

**Common Patterns:**
- **Frontend ↔ Backend:** HTTP REST API (axios, fetch)
- **Backend ↔ SageMaker:** boto3 SageMaker Runtime
- **Backend ↔ S3:** boto3 S3 client
- **Evaluation ↔ ML Package:** Direct Python imports (workspace dependency)
- **Batch Processing:** S3 events → Lambda → SQS → ECS worker

Document:
1. API endpoints with request/response schemas
2. Data storage locations (S3 buckets, structure)
3. Authentication/authorization approach
4. Error handling and retry strategies

### Phase 6: Infrastructure Planning

Design AWS infrastructure using CDK patterns. Reference `references/cdk-patterns.md`.

**Key Decisions:**

1. **ML Inference Deployment:**
   - SageMaker endpoint (real-time inference, scale-to-zero for dev)
   - Lambda (simple models, low latency requirements)
   - ECS (custom inference, complex preprocessing)

2. **Backend Deployment:**
   - ECS Fargate (FastAPI with auto-scaling)
   - Lambda + API Gateway (serverless, simple APIs)

3. **Frontend Deployment:**
   - S3 + CloudFront (static export from Next.js)
   - Amplify (integrated deployment)
   - Vercel (external hosting)

4. **Batch Processing:**
   - AWS Batch (large-scale compute)
   - ECS tasks (containerized jobs)
   - Step Functions (orchestration)

5. **Data Storage:**
   - S3 (primary data storage with versioning)
   - RDS/DynamoDB (if database needed)

**Environment Strategy:**
- **dev:** Scale-to-zero, minimal instances, cost-optimized
- **prod:** High availability, auto-scaling, performance-optimized

### Phase 7: Configuration Management

Plan configuration structure in `config/` directory:

**config/infra.yaml:**
```yaml
dev:
  ml_endpoint:
    model_id: model-name
    instance_type: ml.g5.xlarge
    min_instance_count: 0  # Scale to zero
    max_instance_count: 1
  compute:
    task_cpu: 256
    task_memory: 512

prod:
  ml_endpoint:
    model_id: model-name
    instance_type: ml.p4d.24xlarge
    min_instance_count: 1
    max_instance_count: 5
  compute:
    task_cpu: 1024
    task_memory: 2048
```

## Implementation Guidance

After completing the design document and repo structure planning:

### 1. Initialize Repository Structure

```bash
# Create root directories
mkdir -p config data/raw data/processed scratch

# Initialize workspace
cat > pyproject.toml << 'EOF'
[tool.uv.workspace]
members = ["packages/*"]
EOF

# Copy workspace root configuration
# Use assets/pyproject-templates/workspace-root.toml as base

# Create .gitignore
# Use assets/gitignore-template
```

### 2. Create Packages

For each package:

```bash
# Create package directory
mkdir -p packages/package-name/src/package_name
mkdir -p packages/package-name/tests/package_name

# Create pyproject.toml
# Use appropriate template from assets/pyproject-templates/

# Create __init__.py files
touch packages/package-name/src/package_name/__init__.py
touch packages/package-name/tests/package_name/__init__.py

# Create README.md
echo "# Package Name" > packages/package-name/README.md
```

### 3. Create Frontend (if needed)

```bash
# Create Next.js app
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir

# Setup shadcn/ui
cd frontend
npx shadcn@latest init

# Install common components
npx shadcn@latest add button card input form
```

Reference `references/webapp-patterns.md` for detailed frontend setup.

### 4. Setup Infrastructure

```bash
# Create CDK structure
mkdir -p packages/infra/src/infra/constructs
mkdir -p packages/infra/src/infra/stacks

# Create app.py entry point
# Reference cdk-patterns.md for structure

# Create cdk.json
cat > packages/infra/cdk.json << 'EOF'
{
  "app": "python app.py",
  "context": {}
}
EOF
```

Reference `references/cdk-patterns.md` for infrastructure patterns.

### 5. Development Setup

```bash
# Install Python dependencies
uv sync

# Setup pre-commit hooks
uv run pre-commit install

# Start development
# Backend: cd packages/backend && uv run uvicorn backend.main:app --reload
# Frontend: cd frontend && npm run dev
```

## Reference Files

This skill includes comprehensive reference documentation:

### references/repo-structure-patterns.md
Complete repository structure patterns including:
- Standard monorepo layout
- Package types and purposes (ML, eval, data-util, shared, infra, webapp)
- Directory conventions (config/, data/, scratch/)
- Workspace dependencies
- Scaling considerations

### references/package-patterns.md
Python package patterns including:
- Standard package structure (src layout with hatchling)
- pyproject.toml patterns for different package types
- CLI patterns using Click
- Configuration loading patterns with YAML and Pydantic
- **Pydantic Best Practices** (CRITICAL: Always use Pydantic models over bare dicts)
- **Logging Best Practices with loguru** (CRITICAL: Always use loguru over standard logging)
- Module organization by package size
- Testing structure
- **Preferred libraries** (PyTorch, Transformers, Strands Agents, loguru)

### references/naming-conventions.md
Comprehensive naming standards:
- PEP 8 Python naming (packages, modules, classes, functions)
- Modern type hints (Python 3.10+, no typing.List/Dict/Optional)
- File and directory naming
- AWS resource naming
- CLI command naming
- Import organization
- Documentation string conventions

### references/cdk-patterns.md
AWS CDK infrastructure patterns:
- Infrastructure package structure
- CDK app entry point (app.py)
- Configuration loading
- Stack patterns
- Reusable construct patterns
- Common AWS service patterns (Lambda, ECS, S3+CloudFront, SageMaker)
- **Bedrock patterns (PREFERRED for LLMs)** with IAM permissions and usage examples
- Bedrock vs SageMaker decision guide
- Deployment commands
- Best practices

### references/integration-patterns.md
Component integration patterns:
- Frontend ↔ Backend (HTTP REST API)
- Backend ↔ SageMaker (boto3 runtime)
- **Backend ↔ Bedrock (PREFERRED for LLMs)** using Strands Agents
- **LLM Orchestration with Strands Agents** (tool calling, multi-step reasoning)
- **Multi-agent patterns** with Strands Agents (A2A, collaboration)
- Bedrock vs SageMaker decision guide
- Data processing ↔ S3 (boto3 S3)
- Evaluation ↔ ML package (Python imports)
- Batch processing patterns (S3 events, Lambda, SQS)
- Configuration sharing
- Authentication & authorization
- Error handling & retries
- Monitoring & logging

### references/webapp-patterns.md
Web application patterns:
- Frontend directory structure (Next.js + Tailwind + shadcn/ui)
- Backend package structure (FastAPI)
- API client setup
- React Query integration
- shadcn/ui component usage
- FastAPI application setup
- Pydantic models
- Dockerfile for backend
- Local development workflow
- Building and deployment

### references/eval-patterns.md
Evaluation package patterns:
- Evaluation package structure
- CLI interface for running evaluations
- Configuration patterns
- Core components (evaluator, ground truth loader, metrics calculator)
- Report and visualization generation
- Usage examples
- Best practices for reproducibility

## Assets

### assets/design-template.md
Comprehensive design document template with sections for:
- Executive summary, requirements, architecture
- Repository structure, data management
- ML/AI components, API design
- Infrastructure & deployment
- Security, testing, monitoring
- Timeline & risks

### assets/pyproject-templates/
Template pyproject.toml files for:
- `shared.toml` - Shared utilities package
- `ml-package.toml` - ML/AI processing package
- `eval.toml` - Evaluation package
- `data-util.toml` - Data utility package
- `backend.toml` - FastAPI backend package
- `infra.toml` - CDK infrastructure package
- `workspace-root.toml` - Workspace root configuration

### assets/gitignore-template
Standard .gitignore for Python/Node.js/CDK projects covering:
- Python artifacts, virtual environments, testing, type checking
- Next.js build outputs, Node.js modules
- CDK outputs
- Environment variables
- Scratch directory
- Data files (configurable)
- AWS credentials, logs

### assets/pre-commit-config.yaml
Pre-commit hooks configuration with:
- Ruff for linting and formatting
- mypy for type checking
- General file cleanup (trailing whitespace, EOF, YAML/JSON/TOML validation)
- Debug statement detection
- Install with: `uv run pre-commit install`

## Best Practices

1. **Design First, Code Second**
   - Always create comprehensive design document before scaffolding
   - Get user buy-in on architecture before implementation

2. **Start Simple**
   - Begin with minimal packages needed
   - Add packages only when clear need emerges
   - Avoid premature optimization

3. **Clear Responsibilities**
   - Each package has one clear purpose
   - Avoid overlap between packages
   - Document integration points explicitly

4. **Follow Conventions**
   - Use PEP 8 naming consistently
   - Modern type hints (no typing.List/Dict/Optional)
   - Standard directory structures

5. **Use Pydantic Models, Not Bare Dicts**
   - ALWAYS use Pydantic models for configuration, API schemas, data validation
   - Load YAML configs into Pydantic models with validation
   - Use pydantic-settings for environment variables
   - Only use bare dicts for JSON serialization intermediates

6. **Use Preferred Libraries**
   - PyTorch + HuggingFace Transformers for ML (not TensorFlow/Keras)
   - AWS Strands Agents for LLM orchestration (not LangChain/LlamaIndex)
   - Bedrock for LLM inference (not self-hosted models when possible)
   - loguru for logging (not standard logging module)

7. **Cost-Conscious Infrastructure**
   - Dev environments: Scale-to-zero, minimal resources
   - Prod environments: Right-sized, auto-scaling
   - Document cost implications

8. **Documentation**
   - Clear README for each package
   - API documentation (FastAPI auto-generates)
   - Design document as source of truth

9. **Testing & Quality**
   - Setup pre-commit hooks early (use provided pre-commit-config.yaml)
   - Use pytest, coverage requirements
   - Include evaluation package for ML systems

## Related Skills

Use the `python-architecture` skill after the project exists and you need to
audit or reshape the codebase. That skill covers dependency injection,
composition root wiring, layer separation, the repository pattern for
local/cloud storage, classes over loose functions, and a 28-item audit
checklist.

## Common Pitfalls to Avoid

1. **Don't use bare dicts** - ALWAYS use Pydantic models for structured data
2. **Don't create too many packages** - More packages = more complexity
3. **Don't skip the design phase** - Jumping to code leads to rework
4. **Don't ignore data flows** - Document how data moves through system
5. **Don't use old type hints** - Use modern Python 3.10+ syntax (no typing.List/Dict/Optional)
6. **Don't put frontend in packages/** - Frontend goes in frontend/ directory
7. **Don't forget scratch/** - Add to .gitignore for temporary test scripts
8. **Don't use wrong libraries** - Use PyTorch/Transformers/Strands Agents/loguru (not TensorFlow/LangChain/logging)
9. **Don't skip evaluation packages** - Essential for ML systems quality

## Example Usage

**User:** "Set up a full-stack project with frontend, backend, and infrastructure for document classification using ML"

**Response:**
1. Ask discovery questions about:
   - Document types and volumes
   - Classification categories
   - Real-time vs batch processing
   - User interface requirements

2. Create design document covering:
   - Architecture: Frontend → Backend API → SageMaker endpoint
   - Packages: shared, classifier (ML), eval, backend, infra
   - Data flow: Upload → S3 → Classification → Results display
   - Infrastructure: ECS (backend), SageMaker (inference), S3+CloudFront (frontend)

3. Plan repository structure:
   ```
   document-classifier/
   ├── frontend/           # Next.js UI for upload/results
   ├── packages/
   │   ├── shared/        # Common types
   │   ├── classifier/    # Document classification ML
   │   ├── eval/          # Classification metrics
   │   ├── backend/       # FastAPI API
   │   └── infra/         # CDK stacks
   ├── config/
   │   └── infra.yaml
   └── data/
       └── evaluation/    # Test datasets
   ```

4. Guide implementation following the phases above

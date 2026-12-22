---
name: python-architecture
description: >-
  Align a Python codebase with the standard architecture: uv monorepo layout, packaging,
  dependency wiring, configuration, separation of concerns, and test structure. Use to
  create, restructure, or audit a Python project, for example "align architecture",
  "restructure project", "fix project layout", "audit architecture", or "refactor to
  packages". To plan and scaffold a new project from scratch, use project-design.
---

# Python Architecture Alignment

Use this skill when you receive a Python codebase (new or existing) that must
conform to our standard architecture. The skill applies to any task that
creates, restructures, or audits a Python project's layout, packaging,
dependency wiring, configuration, separation of concerns, or test structure.

**Trigger phrases:** "align architecture", "restructure project", "fix project
layout", "audit architecture", "refactor to packages", "our standard
structure", "/python-architecture".

**Related skill:** Use `project-design` when you need to plan and scaffold a
new project from scratch. Use this skill when you need to audit or reshape an
existing codebase.

---

## How to use this skill

1. Read the codebase you are working on.
2. Walk through each guideline below and compare it to the current state.
3. Produce a gap report that lists every deviation.
4. For an `implement` task, fix each gap. For a `review` or `explore` task,
   report the gaps and stop.

---

## Guideline 1 — uv monorepo with a `packages/` workspace

Every non-trivial project is a uv workspace monorepo. The root
`pyproject.toml` declares the workspace and links every member through
`[tool.uv.sources]`.

### What good looks like

```toml
# root pyproject.toml
[project]
name = "my-project"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "shared",
    "eval",
    "infra",
]

[tool.uv.workspace]
members = ["packages/*"]

[tool.uv.sources]
shared = { workspace = true }
eval = { workspace = true }
infra = { workspace = true }
```

Alternate layouts are valid when they fit the project:

```toml
# Multiple member directories
[tool.uv.workspace]
members = ["packages/*", "libs/*", "app"]

# With a services directory for deployment units
[tool.uv.workspace]
members = ["packages/*", "services/**/*"]

# Or a projects/ convention
[tool.uv.workspace]
members = ["projects/*"]
```

### Rules

- The workspace root is **not** an installable application. It aggregates
  members and declares shared dev tooling.
- The default member directory is `packages/`. Other names are acceptable
  when they better describe the contents — `projects/`, `libs/`, `app/`,
  or domain-specific names. The key rule is that every member lives in a
  clearly named subdirectory, not at the repo root.
- Use sub-groups when the repo has many members of the same kind:
  `packages/models/` for ML model implementations, `libs/` for internal
  libraries, etc.
- Exclude non-Python members (e.g. a Next.js frontend) with the workspace
  `exclude` key.
- Each member declares its own `pyproject.toml` with its own dependencies.
  Cross-member dependencies use `{ workspace = true }` sources.

### Common violations

- Flat single-package layout when the repo has distinct concerns (ML logic,
  handler, eval, infra).
- Dependencies between members declared as PyPI packages instead of workspace
  sources.
- Multiple `requirements.txt` files instead of a workspace.

---

## Guideline 2 — src-layout per package

Every workspace member uses the src-layout convention.

### What good looks like

```
packages/
  my-package/
    pyproject.toml
    src/
      my_package/
        __init__.py
        core.py
        config.py
    tests/
      test_core.py
      test_config.py
```

### Rules

- The installable code lives in `src/<package_name>/`. The package directory
  name uses underscores; the distribution name uses hyphens.
- Each package declares the wheel target in `pyproject.toml`:
  ```toml
  [tool.hatch.build.targets.wheel]
  packages = ["src/my_package"]
  ```
- Tests live in `tests/` at the same level as `src/`, inside the member
  directory. Tests mirror the source structure and use the `test_` prefix.
- Use Hatchling as the build backend. Set `[tool.uv] package = true` so uv
  treats the member as installable. Only use setuptools when a build step
  (e.g. C extensions) requires it.

### Common violations

- Code at the package root with no `src/` directory.
- Tests mixed into the `src/` tree.
- The package directory name does not match the distribution name (hyphens
  vs. underscores).

---

## Guideline 3 — Shared types and configuration package

A `shared` (or `<project>-shared`) package is the leaf of the dependency
graph. It holds Pydantic models, enums, type aliases, base configuration
classes, and lightweight utilities that multiple packages need. It has zero
ML or handler dependencies.

### What good looks like

```
packages/
  shared/
    src/
      shared/
        __init__.py
        types.py      # Pydantic models, dataclasses, type aliases
        config.py     # BaseConfig with from_yaml(), env loading
        enums.py      # StrEnum definitions
        utils.py      # Small shared helpers (logging setup, path helpers)
```

### Rules

- The shared package depends only on `pydantic`, lightweight utility
  libraries (e.g. `loguru`), and standard-library modules.
- Domain packages import types from `shared`. The shared package never imports
  from domain packages.
- Configuration uses Pydantic `BaseModel` (not `BaseSettings` for library
  config). Use `BaseSettings` only in the top-level application package that
  reads environment variables.
- Provide a `from_yaml()` classmethod on config models for file-based loading.
- Compose configs via nested Pydantic models, not flat dictionaries.
- Shared utilities belong here when they are small, stateless, and used by
  three or more packages. Move a utility out if it grows complex or pulls in
  heavy dependencies.

### Common violations

- Types scattered across domain packages with no shared root.
- Configuration as raw dictionaries or untyped dataclasses.
- The shared package importing ML frameworks.
- A shared package that becomes a dumping ground for large, domain-specific
  logic. Keep it lightweight.

---

## Guideline 4 — Composition over inheritance

Prefer composition (injecting a collaborator through the constructor) over
inheritance for code reuse. Use inheritance only for two purposes:

1. Defining a polymorphic interface (ABC or Protocol).
2. Sharing small, concrete helper methods across implementations of that
   interface (ABC with helper methods).

### What composition looks like

The class receives its dependency as a constructor argument. The dependency
is typed as an interface, not a concrete class.

```python
# packages/extractor/src/extractor/engine.py
from typing import Protocol
from extractor.types import ExtractionResult
from PIL import Image

class ExtractionEngine(Protocol):
    """Interface for extraction backends."""
    def extract(self, image: Image.Image) -> ExtractionResult: ...
```

```python
# packages/extractor/src/extractor/extractor.py
from extractor.engine import ExtractionEngine

class Extractor:
    """Delegates extraction to a composed engine."""

    def __init__(self, engine: ExtractionEngine) -> None:
        self.engine = engine

    def extract(self, image: Image.Image) -> ExtractionResult:
        return self.engine.extract(image)
```

The `Extractor` does not inherit from anything. It receives its engine
through composition. The engine can be a Bedrock backend, a SageMaker
endpoint, or a local model — the `Extractor` does not know or care.

### When inheritance is justified

Use an ABC with concrete helper methods when every implementation needs the
same shared behavior and that behavior operates on the same internal state.

```python
# packages/processor/src/processor/enrichment/base.py
from abc import ABC, abstractmethod

class BaseEnricher(ABC):
    """Base class for entity enrichers with shared image helpers."""

    def __init__(self, embedding_client: BedrockEmbeddingClient | None = None):
        self._embedding_client = embedding_client

    @property
    @abstractmethod
    def supported_entity_type(self) -> EntityType: ...

    @abstractmethod
    def enrich(self, context: EnrichmentContext) -> EntityDetail: ...

    def _extract_crop(
        self, image: Image.Image, bbox_coords: tuple[int, int, int, int]
    ) -> Image.Image:
        """Shared helper: crop an entity from the full image."""
        ...

    def _embed_crop(self, context: EnrichmentContext) -> list[float] | None:
        """Shared helper: embed a cropped entity image."""
        ...
```

Every enricher (`VehicleEnricher`, `FirearmEnricher`, `AnimalEnricher`)
inherits `BaseEnricher` to get the shared crop and embed helpers. This is
justified because the helpers operate on the same `_embedding_client` state
that the base class owns.

### Composition via factory

A factory class composes the enrichers and routes by entity type at runtime:

```python
class EnricherFactory:
    def __init__(self, config: EnrichmentConfig, ...):
        self.enrichers: dict[EntityType, BaseEnricher] = {}
        self._register_enrichers()

    def _register_enrichers(self) -> None:
        if self.config.enable_vehicle_enrichment:
            self.enrichers[EntityType.VEHICLE] = VehicleEnricher(...)
        ...

    def enrich(self, entity: Entity, image: Image.Image, ...) -> EntityDetail:
        enricher = self.enrichers.get(entity.entity_type)
        return enricher.enrich(context) if enricher else DefaultEntityDetail()
```

### Rules

- Prefer composition for code reuse. A class that needs behavior from another
  class should receive it as a constructor argument, not inherit from it.
- Use inheritance only for polymorphism (ABC/Protocol) or for sharing small
  concrete helper methods in a base class.
- Maximum inheritance depth: 2 levels (interface → concrete). Deeper
  hierarchies are a design smell.
- Never use mixins or multiple inheritance for behavior sharing.
- If a base class has more than 3–4 shared concrete methods, consider
  extracting those into a composed helper class instead.
- A factory or registry that routes to implementations is composition, not
  inheritance. Use it when dispatch logic is needed.

### Common violations

- Inheriting from a concrete class to reuse its methods instead of composing
  it.
- A base class with 10+ methods where subclasses only override 2. That base
  class is doing too much.
- Multiple inheritance or mixins to bolt on logging, validation, or caching.
  Use a composed decorator or wrapper instead.
- A deep class hierarchy (3+ levels) where each level adds a few methods.
  Flatten it into composition.

---

## Guideline 5 — ABC or Protocol interfaces for pluggable components

Define interfaces where multiple implementations exist or will exist. Place
the interface in the shared or domain package. Place each implementation in
its own package.

### What good looks like

```python
# packages/shared/src/shared/types.py
from abc import ABC, abstractmethod

class TranslationModel(ABC):
    @abstractmethod
    def translate(self, text: str, source: str, target: str) -> str: ...

    @abstractmethod
    def load(self) -> None: ...

    @property
    @abstractmethod
    def name(self) -> str: ...
```

```python
# packages/models/nllb/src/nllb/model.py
from shared.types import TranslationModel

class NLLBModel(TranslationModel):
    def translate(self, text: str, source: str, target: str) -> str:
        ...
```

### When to use ABC vs Protocol

| Use this | When | Examples |
|----------|------|----------|
| **Protocol** | Small contract (1–3 methods), no shared behavior, no `isinstance` dispatch needed, structural typing suffices | `ExtractionEngine`, `Store`, `AudioTransform` |
| **ABC** | Implementations share concrete helper methods in the base class, or a factory needs `isinstance` dispatch, or you want a default method implementation | `BaseEnricher` (shared crop/embed helpers), `TranslationModel` (default `translate_batch()`) |

### Rules

- Use `ABC` with `@abstractmethod` when you control the interface and want
  enforcement. Use `Protocol` when you want structural typing without
  requiring inheritance.
- One interface per concern: embedding, translation, extraction, synthesis.
- Implementations live in separate packages, especially ML model
  implementations. Each model gets its own package under `packages/models/`.

### Common violations

- Concrete classes with no interface when multiple backends exist.
- All model implementations in a single package behind if/elif chains.
- Protocol or ABC defined in the same module as the concrete implementation.

---

## Guideline 6 — Constructor injection with a composition root

Wire dependencies through constructor arguments. Centralize all wiring in a
single composition-root module (typically `factories.py` or the application's
`main.py`).

### What good looks like

```python
# packages/cli/src/cli/factories.py
"""Factory functions for wiring pipeline components.

This module is the composition root. It is the only file that imports
concrete implementations from all packages.
"""

from shared.types import TranslationModel


def create_translation_model(name: str) -> TranslationModel:
    match name:
        case "nllb":
            from nllb.model import NLLBModel
            return NLLBModel()
        case "seamless":
            from seamless.model import SeamlessModel
            return SeamlessModel()
        case _:
            raise ValueError(f"Unknown model: {name}")
```

### Rules

- No DI container or service locator framework. Use plain constructor
  injection.
- The composition root is the **only** module that imports concrete
  implementations from multiple packages. All other modules depend on
  interfaces only.
- Use `match`/`case` for factory dispatch. Use function-local imports in
  factory branches to defer heavy dependencies.
- For FastAPI, use `Depends()` for request-scoped injection and
  `app.state` for application-scoped singletons. Wire both in the lifespan
  or startup handler.
- For registries (workflow engines, component systems), use a typed
  `Registry` class with `register()` / `get()` methods. Register components
  at startup from the composition root.

### Common violations

- Importing concrete implementations throughout the codebase instead of
  going through the composition root.
- Global singletons created at module level instead of wired at startup.
- A DI container that hides wiring behind magic.

**Clarification:** An adapter may create its own private client (e.g.
`boto3.client("s3")` inside `S3Store.__init__`). That is adapter-internal
wiring, not a composition-root concern. The rule is that **domain code**
never picks which adapter to use — the composition root does.

---

## Guideline 7 — Layer separation

Every project follows a layered dependency flow. Upper layers depend on lower
layers. Lower layers never import from upper layers.

```
Layer 4 — Infrastructure    (CDK stacks, Terraform, Dockerfiles)
Layer 3 — Handlers/Gateway  (FastAPI, Lambda, CLI, SageMaker serve)
Layer 2 — Domain/ML         (models, pipelines, evaluation, datasets)
Layer 1 — Shared            (types, config, enums, utilities)
```

### Rules

- **Shared (L1)** has no upward dependencies.
- **Domain (L2)** imports from Shared. It never imports from Handlers or
  Infra.
- **Handlers (L3)** imports from Domain and Shared. This is where the
  composition root lives.
- **Infra (L4)** imports from Shared (for config) and may reference Handler
  entry points, but never imports domain logic.

### Standard package roles

| Role | Package name pattern | Layer |
|------|---------------------|-------|
| Shared types/config | `shared`, `<project>-shared` | L1 |
| ML model implementation | `models/<model-name>` | L2 |
| Evaluation/benchmarking | `eval`, `<project>-eval` | L2 |
| Dataset management | `dataset`, `<project>-datasets` | L2 |
| Training | `training`, `finetune` | L2 |
| API gateway | `api`, `ai-gateway` | L3 |
| CLI | `cli` | L3 |
| Inference container | `inference-container` | L3 |
| Infrastructure | `infra`, `<project>-infra` | L4 |

### Internal package structure for larger packages

When a single workspace member grows large enough to have its own domain
logic, service orchestration, and external adapters, organize it internally
using this directory convention:

```
packages/
  processor/
    src/
      processor/
        __init__.py
        domain/          # Domain models and business rules
          models.py
          rules.py
        service_layer/   # Use-case orchestration (Service classes)
          processing.py
        interfaces/      # ABC / Protocol definitions (ports)
          job_saver.py
          result_saver.py
        implementations/ # Concrete adapters (local, cloud)
          local_job_saver.py
          dynamodb_job_saver.py
        config.py
```

`domain/` maps to L2 internals, `service_layer/` to L3 orchestration
within the package, and `implementations/` holds the adapters.

### Common violations

- Handler logic mixed into ML model packages.
- Infrastructure importing domain types that pull in ML frameworks.
- Evaluation packages that also serve as the API.

---

## Guideline 8 — Internal package organization

When a package represents a domain (ML training, data processing, entity
extraction), split it by **concern** into subdirectories. Each subdirectory
groups the modules that belong to one aspect of the domain. Do not leave a
package as a flat list of 20+ modules.

### Split by domain concern, not by technical layer

Organize subdirectories around what the code does in the domain, not around
generic technical categories. `augment/` is better than
`utils/augmentation/`. `engines/` is better than `helpers/extraction/`.

### Example — wakeword training package (HS-One)

```
packages/
  wakeword/
    src/
      wakeword/
        augment/        # audio augmentation transforms
        data/           # dataset management, manifests, curation
        features/       # feature extraction (mel, pcen, vad, embeddings)
        train/          # training loop, callbacks, export
          models/       # model architectures (cnn1d, dnn, gru, lstm)
        experiment/     # experiment tracking, ablation, comparison
        compat/         # backward compatibility helpers
        cli.py          # CLI entry point
      wakeword_eval/    # separate distribution in same member
        suites/         # test suites by type (isolated, continuous, false_alarm)
        metrics.py
        scorer.py
        threshold.py
```

### Example — extraction package (DHS-CBP)

```
packages/
  extractor/
    src/
      extractor/
        engines/        # backend implementations (bedrock, sagemaker, local)
        engine.py       # ExtractionEngine Protocol
        extractor.py    # main Extractor class (composes an engine)
        config.py
        types.py
  processor/
    src/
      processor/
        enrichment/     # enricher implementations by entity type
          base.py       # BaseEnricher ABC
          enricher_factory.py
          vehicle_enricher.py
          firearm_enricher.py
        types.py
        config.py
```

### Common subdirectory names

| Name | Purpose |
|------|---------|
| `augment/` | Data augmentation transforms |
| `data/` | Dataset management, manifests, loaders |
| `features/` | Feature extraction and preprocessing |
| `train/` | Training loop, callbacks, export |
| `models/` | Model architectures or model implementations |
| `engines/` | Backend implementations for a Protocol |
| `enrichment/` | Post-processing enrichment by type |
| `experiment/` | Experiment tracking and comparison |
| `suites/` | Evaluation or test suites |
| `interfaces/` | ABC or Protocol definitions (ports) |
| `implementations/` | Concrete adapters (local, cloud) |

### Rules

- Split by domain concern, not by technical layer.
- Each subdirectory gets its own `__init__.py` with `__all__` re-exports.
- Keep subdirectories focused. If a subdirectory grows beyond 8–10 modules,
  consider whether it represents two concerns.
- A flat package with 20+ modules and no subdirectories needs splitting.

### Common violations

- A single `utils.py` or `helpers/` directory that holds unrelated code from
  multiple concerns.
- Subdirectories named by technical layer (`controllers/`, `services/`,
  `repositories/`) when the package is a single domain. Use domain names.
- No `__init__.py` re-exports — consumers must know the internal file layout.

---

## Guideline 9 — Handler patterns

Each handler type follows its own established pattern.

### SageMaker model handler

```python
# packages/models/<name>/src/<name>/handler.py
def model_fn(model_dir: str) -> dict[str, Any]:
    """Load the model and return artifacts."""
    ...

def predict_fn(
    input_data: Any,
    model_artifacts: dict[str, Any],
) -> Any:
    """Run inference on a single input."""
    ...
```

### FastAPI application

```python
# packages/api/src/api/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Wire dependencies at startup
    app.state.settings = load_settings()
    yield
    # Cleanup at shutdown

app = FastAPI(lifespan=lifespan)
```

### Click / Typer CLI — distributed ownership

Each package owns its own CLI commands. The root CLI entry point assembles
subgroups from each package. Do not create a centralized `packages/cli/`
package that imports from every other package.

**Each package defines its own commands:**

```python
# packages/wakeword/src/wakeword/cli.py
import click

@click.group()
def wakeword() -> None:
    """Wake word training and data commands."""

@wakeword.command()
@click.option("--config", type=click.Path(exists=True))
def train(config: str) -> None:
    from wakeword.train.trainer import Trainer
    trainer = Trainer.from_config(config)
    trainer.run()

@wakeword.command()
def dataset() -> None:
    ...
```

```python
# packages/sagemaker/src/wakeword_sagemaker/cli.py
import click

@click.group()
def sagemaker() -> None:
    """SageMaker pipeline and container commands."""

@sagemaker.command()
def pipeline() -> None:
    ...
```

**The root entry point is thin — it just assembles subgroups:**

```python
# packages/wakeword/src/wakeword/main.py  (or a thin root cli package)
import click

@click.group()
def main() -> None:
    """Project CLI."""

# Register subgroups from each package
from wakeword.cli import wakeword
main.add_command(wakeword)

# Optional: register from other packages if installed
try:
    from wakeword_sagemaker.cli import sagemaker
    main.add_command(sagemaker)
except ImportError:
    pass
```

The `try`/`except ImportError` pattern means optional package commands only
appear when that package is installed — clean optional behavior.

Both Click and Typer are accepted. The CLI command function should delegate
to a service class or the composition root. It should not contain multi-step
orchestration logic itself.

Register the CLI in the package's `pyproject.toml`:

```toml
[project.scripts]
my-cli = "wakeword.main:main"   # Click
my-cli = "wakeword.main:app"    # Typer
```

### Lambda handler

```python
# packages/handler/src/handler/main.py
from shared.config import Settings

def lambda_handler(event: dict, context: Any) -> dict:
    settings = Settings.from_env()
    # Delegate to domain logic
    result = process(event, settings)
    return {"statusCode": 200, "body": result}
```

### Domain objects initialized with dependencies

The core pattern that connects handlers to domain logic: a domain class
receives its dependencies (config, data-lookup clients, model clients) in
the constructor and exposes an `.execute()` / `.extract()` / `.run()`
method. The handler creates the object and calls the method.

```python
# packages/processor/src/processor/extractor.py
class Extractor:
    """Domain object that performs extraction."""

    def __init__(self, config: ExtractorConfig, data_lookup: DataLookup):
        self.config = config
        self.data_lookup = data_lookup

    def execute(self, document: Document) -> ExtractionResult:
        """Run the full extraction pipeline."""
        context = self.data_lookup.fetch(document.id)
        result = self._process(document, context)
        return result

    def _process(self, document: Document, context: Context) -> ExtractionResult:
        ...
```

The handler (CLI, Lambda, API route, container serve) wires the object:

```python
# In a CLI command
config = ExtractorConfig.from_yaml("config.yaml")
lookup = create_data_lookup(config)  # from composition root
extractor = Extractor(config, lookup)
result = extractor.execute(document)
```

This pattern makes the domain object testable in isolation:

```python
# In a test
extractor = Extractor(
    config=test_config,
    data_lookup=LocalDataLookup(root="./test_data"),
)
result = extractor.execute(sample_document)
assert result.status == "success"
```

### Services as deployment units

When handlers are deployment-specific (Lambda functions, containerized
services), they can live in a `services/` directory instead of `packages/`.
Each service is a workspace member with src-layout. It contains only the
thin handler, a Dockerfile (if containerized), and a `pyproject.toml` that
depends on workspace packages for the real logic.

```
services/
  lambda/
    process-data/
      pyproject.toml          # workspace member, depends on packages/processor
      src/
        process_data/
          __init__.py
          handler.py          # thin Lambda handler
      Dockerfile              # if containerized Lambda
  containers/
    inference/
      pyproject.toml          # workspace member, depends on packages/shared, etc.
      src/
        inference/
          __init__.py
          serve.py
      Dockerfile
```

The workspace declaration includes both directories:

```toml
[tool.uv.workspace]
members = ["packages/*", "services/**/*"]
```

This separates what the code does (`packages/`) from how it gets deployed
(`services/`). The service's `pyproject.toml` pulls in workspace packages
as dependencies. The Dockerfile installs the service, which transitively
installs the packages it needs:

```dockerfile
# services/containers/inference/Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Copy the service and the packages it depends on
COPY packages/shared/ /app/packages/shared/
COPY packages/processor/ /app/packages/processor/
COPY services/containers/inference/ /app/services/containers/inference/

# Install the service (pulls in workspace deps transitively)
RUN pip install /app/packages/shared/ /app/packages/processor/ \
    /app/services/containers/inference/

CMD ["python", "-m", "inference.serve"]
```

The serve handler imports and wires the domain object:

```python
# services/containers/inference/src/inference/serve.py
from processor.extractor import Extractor
from processor.config import ExtractorConfig
from shared.local_store import LocalStore

config = ExtractorConfig.from_yaml("/app/config.yaml")
lookup = LocalStore(root="/app/data")
extractor = Extractor(config, lookup)

async def invocations(request):
    document = parse_request(request)
    result = extractor.execute(document)
    return format_response(result)
```

**When a standalone container is unavoidable** (GPU inference with vendor
base images and heavily pinned dependencies), a `requirements.txt` next to
the Dockerfile is acceptable. This is the exception — prefer workspace
members when possible.

### Rules

- Handlers are thin. They parse input, wire dependencies, call domain logic,
  and format output.
- A handler never contains ML logic, data transformation, or business rules.
- Each handler type lives in its own package or service at Layer 3.
- Domain objects receive dependencies in `__init__` and expose an action
  method (`.execute()`, `.extract()`, `.run()`). The handler creates and
  calls them.
- Prefer making services workspace members with `pyproject.toml`. The
  Dockerfile installs the service and its workspace dependencies.
- Use `requirements.txt` only for standalone GPU containers that cannot be
  workspace members due to dependency conflicts.
- Each package owns its own CLI commands. Do not create a centralized `cli`
  package that imports from every other package. The root entry point
  assembles subgroups; optional package commands use `try`/`except
  ImportError`.

---

## Guideline 10 — Configuration approach

### Rules

- Use Pydantic `BaseModel` for all structured configuration.
- Load from YAML with a `from_yaml()` classmethod on the config model.
- Compose nested configs as nested Pydantic models:
  ```python
  class TranslatorConfig(BaseModel):
      nllb: NLLBConfig
      seamless: SeamlessConfig
      kokoro: KokoroConfig
  ```
- Use `StrEnum` for all enumerated values (model names, provider types,
  environment names).
- Reserve `BaseSettings` (with environment variable binding) for the
  top-level application entry point only.
- Never pass raw dictionaries as configuration between modules.
- Always use Pydantic `Field(...)` with descriptions for config fields.
- When configuration comes from CLI flags (Click/Typer options), parse them
  in the CLI layer and pass a validated Pydantic model to the service layer.
  Do not forward raw keyword arguments or untyped dictionaries.

---

## Guideline 11 — Import conventions

### Rules

- Use **absolute imports** throughout. No relative imports.
  ```python
  # Good
  from shared.config import BaseConfig
  from my_package.core import process

  # Bad
  from .core import process
  from ..shared.config import BaseConfig
  ```
- Use `__init__.py` to re-export the public API of a package. Declare
  `__all__` explicitly.
  ```python
  # packages/shared/src/shared/__init__.py
  from shared.types import TranslationModel, EmbeddingModel
  from shared.config import BaseConfig

  __all__ = ["TranslationModel", "EmbeddingModel", "BaseConfig"]
  ```
- Never import inside a function body **unless** you are:
  1. Deferring a heavy dependency in a factory branch (composition root).
  2. Breaking a circular import with a documented reason.
- Cross-package imports use the package name as installed by the workspace
  (e.g. `from shared.types import ...`, not from a file path).

### Shallow imports

Expose all key interfaces at the package root or one level deep. External
consumers should never need a deep import chain.

```python
# Good — shallow imports (root or one level deep)
from extractor import Extractor
from extractor.engine import ExtractionEngine
from extractor.types import ExtractionResult
from processor.enrichment import BaseEnricher

# Bad — deep import chain
from extractor.engines.bedrock.vision import BedrockVisionEngine
from processor.enrichment.vehicle.detail import VehicleDetailExtractor
```

Re-export key interfaces in `__init__.py` files so that the shallow path
works:

```python
# packages/extractor/src/extractor/__init__.py
from extractor.extractor import Extractor
from extractor.engine import ExtractionEngine

__all__ = ["Extractor", "ExtractionEngine"]
```

```python
# packages/processor/src/processor/enrichment/__init__.py
from processor.enrichment.base import BaseEnricher
from processor.enrichment.enricher_factory import EnricherFactory

__all__ = ["BaseEnricher", "EnricherFactory"]
```

### Package README convention

Every workspace member MUST have a `README.md` that documents the public
API. Agents read this README before they write import statements. This
prevents agents from creating new interfaces when one already exists.

**Required sections:**

```markdown
# Package Name

One-paragraph description of what this package does.

## Public API

\```python
from package_name import ClassName
from package_name.types import InputModel, OutputModel
from package_name.config import PackageConfig
\```

## CLI

\```bash
uv run package-name <command> [options]
\```

| Command | Description |
|---------|-------------|
| `command-one` | What it does |
| `command-two --flag` | What it does |

## Key Modules

- `module.py` -- Description of what it does
- `subdir/` -- Description of what this subdirectory contains

## Used By

other-package, cli, api
```

Include the **CLI** section when the package registers CLI commands in
`[project.scripts]`. Omit it for library-only packages that expose no
commands.

**Example (from DHS-CBP extractor):**

```markdown
# Extractor

Entity extraction engines for the scanning system.

## Public API

\```python
from extractor import Extractor, ExtractionEngine
from extractor.types import ExtractionResult, Entity, EntityType
from extractor.config import ExtractorSettings
\```

## Key Modules

- `extractor.py` -- Main Extractor class with unified extraction interface
- `engine.py` -- ExtractionEngine Protocol
- `engines/` -- Backend implementations (bedrock, sagemaker, local)
- `config.py` -- ExtractorSettings configuration
- `types.py` -- Extraction result types

## Used By

processor, eval, search-agent
```

**Example with CLI (wakeword training package):**

```markdown
# Wakeword

Wake word model training, data pipeline, and experiment management.

## Public API

\```python
from wakeword.train import Trainer
from wakeword.augment import AugmentationPipeline
from wakeword.experiment import ExperimentRunner
from wakeword.data import Manifest
\```

## CLI

\```bash
uv run wakeword <command> [options]
\```

| Command | Description |
|---------|-------------|
| `train --config path/to/config.yaml` | Train a wake word model |
| `dataset curate --source raw/ --out processed/` | Curate a training dataset |
| `experiment run --config sweep.yaml` | Run an experiment sweep |
| `experiment compare exp-1 exp-2` | Compare two experiment results |
| `quantize --model path/to/model.pt` | Export a quantized model |

## Key Modules

- `augment/` -- Audio augmentation transforms
- `data/` -- Dataset management, manifests, curation
- `features/` -- Feature extraction (mel, pcen, vad)
- `train/` -- Training loop, callbacks, model export
- `experiment/` -- Experiment tracking and comparison
- `cli.py` -- CLI entry point

## Used By

wakeword-eval, sagemaker, app
```

The "Public API" section is the single source of truth for how other
packages import from this one. When you add a new public interface, update
the README. When you consume a package, read its README first.

---

## Guideline 12 — Testing structure

### Rules

- Tests live in `packages/<member>/tests/`, not inside `src/`.
- Test files use the `test_` prefix and mirror the source module they cover:
  `src/my_package/core.py` -> `tests/test_core.py`.
- For deeper source trees, mirror the directory structure:
  `src/my_package/models/base.py` -> `tests/models/test_base.py`.
- Root `pyproject.toml` configures pytest:
  ```toml
  [tool.pytest.ini_options]
  testpaths = ["packages"]
  ```
  or lists specific member test directories.
- Use `conftest.py` for shared fixtures. Keep fixtures close to the tests
  that use them.
- Separate unit and integration tests when the test suite is large:
  `tests/unit/` and `tests/integration/`.
- Use `unittest.mock` or `pytest`'s `monkeypatch`. Never use timeouts.
- Run tests with `uv run pytest`.

---

## Guideline 13 — Tooling and quality gates

### Rules

- **Python version**: 3.12 or higher. Set `requires-python = ">=3.12"` in
  every `pyproject.toml`.
- **Type hints**: Modern syntax only. Use `dict`, `list`, `tuple`, `X | None`.
  Never use `Dict`, `List`, `Tuple`, `Optional` from `typing`.
- **Linter**: ruff with this baseline configuration:
  ```toml
  [tool.ruff]
  target-version = "py312"
  line-length = 100

  [tool.ruff.lint]
  select = ["E", "F", "I", "UP", "B", "SIM"]
  ```
- **Type checker**: mypy with strict settings where feasible.
- **Pre-commit**: Always configured. Always run after code changes:
  `uv run pre-commit run --all-files`.
- **Package manager**: uv exclusively. Use `uv run <command>` for all Python
  operations.
- Never use `cdk` directly. Deploy through the infra package CLI:
  `uv run infra deploy <args>`.

---

## Guideline 14 — Classes over loose functions

Group related behavior into classes. Do not scatter standalone functions
across a module. A file full of unrelated functions is hard to navigate,
hard to test in isolation, and hides the relationships between the data and
the operations that act on it.

### When to use a class

- **Domain logic** — any concept that holds state or coordinates a multi-step
  operation. Use a class with methods, not a bag of functions that pass
  state through arguments.
- **Handlers** — even a Lambda handler should be a thin class that receives
  its dependencies in `__init__` and exposes a single `handle()` method.
  This makes the handler testable: inject a mock dependency, call `handle()`,
  assert the result.
- **Clients and adapters** — any wrapper around an external service (S3,
  DynamoDB, an ML model, an API) should be a class. The constructor receives
  configuration; the methods perform operations.
- **Pipelines and orchestrators** — a multi-step pipeline is a class. Each
  step can be a method. The pipeline object holds the shared state (config,
  clients, intermediate results).

### When a standalone function is acceptable

- **Pure utility functions** — stateless transformations that take an input
  and return an output with no side effects (e.g. `serialize_record()`,
  `compute_hash()`). These belong in a `utils.py` or `helpers.py` module.
- **Factory functions** — in the composition root only (see Guideline 5).
- **CLI entry points** — Click/Typer decorators create functions, but those
  functions should delegate immediately to a class.

### What good looks like

```python
# Good — domain logic in a class
class BuildingPickerPipeline:
    def __init__(self, config: PipelineConfig, model_client: ModelClient):
        self.config = config
        self.client = model_client

    def run(self, lat: float, lon: float) -> PickResult:
        buildings = self._download_buildings(lat, lon)
        image = self._render(buildings)
        return self._pick(image, buildings)

    def _download_buildings(self, lat: float, lon: float) -> list[Building]:
        ...

    def _render(self, buildings: list[Building]) -> Image:
        ...

    def _pick(self, image: Image, buildings: list[Building]) -> PickResult:
        ...
```

```python
# Bad — loose functions with implicit coupling
def download_buildings(lat, lon, config):
    ...

def render_buildings(buildings, config):
    ...

def pick_building(image, buildings, config, model_client):
    ...

def run_pipeline(lat, lon, config, model_client):
    buildings = download_buildings(lat, lon, config)
    image = render_buildings(buildings, config)
    return pick_building(image, buildings, config, model_client)
```

### The Service Layer pattern

The Service Layer is a thin orchestration class that sits between handlers
and domain logic. It defines the use cases of the application. Each method
is one use case. The service receives its dependencies (repositories,
clients, config) through the constructor.

```python
class ClaimProcessingService:
    def __init__(
        self,
        extractor: SOPExtractor,
        executor: WorkflowExecutor,
        store: JobStatusSaver,
    ):
        self.extractor = extractor
        self.executor = executor
        self.store = store

    def process_claim(self, sop_content: SOPContent, claim: ClaimState) -> PipelineResult:
        spec = self.extractor.extract(sop_content)
        decision = self.executor.execute(spec, claim)
        self.store.save_result(claim.id, decision)
        return PipelineResult(decision=decision, spec=spec)
```

The handler (FastAPI route, Lambda, CLI command) creates the service via the
composition root and calls one method. The service coordinates; the domain
objects do the real work.

### Callable handler classes

When a handler needs constructor-injected dependencies but must present a
single-callable interface (e.g. for a message bus or event dispatcher), use
`__call__`:

```python
class AllocateHandler:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def __call__(self, cmd: AllocateCommand) -> str:
        with self.uow:
            batch_ref = allocate(cmd.line, self.uow.batches)
            self.uow.commit()
            return batch_ref
```

The composition root creates `AllocateHandler(uow=real_uow)` and registers
it. Tests create `AllocateHandler(uow=FakeUnitOfWork())` and call it
directly.

### Rules

- Prefer classes when behavior is stateful, coordinates dependencies, or
  groups related operations on the same data.
- A class groups the data it operates on (via `__init__`) with the methods
  that act on that data.
- Keep classes focused. One class per concern. Split a large class into
  collaborators, not into a class plus loose helper functions.
- Dataclasses and Pydantic models are classes too. Use them for data
  containers.
- Never create a "God module" of many unrelated functions. If functions
  are unrelated, they belong in separate modules or separate classes.
- Watch for overextended classes too. A class that owns adapter creation,
  graph setup, processing, and cleanup should be split into collaborators.
- **No shims inside the package.** A shim is a standalone function that
  wraps a class method and adds no logic — it exists only to avoid updating
  callers. Shims add an indirection layer that hides the real dependency,
  doubles the maintenance surface (update the method and the shim), and
  gives readers two paths to the same behavior with no way to know which
  one is correct. When the callers live in the same repo, update them
  directly and delete the wrapper.
- Shims are acceptable in exactly two situations:
  1. **Published libraries with external consumers** who depend on the old
     API. The shim gives them a deprecation window to migrate.
  2. **Scratch scripts and notebooks** where a one-liner helper wraps a
     verbose class instantiation for quick iteration. These live outside
     the package, never ship, and exist only to save keystrokes during
     exploration.

### Common violations

- A `utils.py` that grows to 500+ lines of unrelated functions. Split it.
- A pipeline implemented as a chain of module-level functions. Use a class.
- A handler that is a bare function receiving 6 arguments. Wrap it in a
  class with constructor injection.
- A "service" module that is just functions. Use a Service class.
- Shim functions that wrap a class method with no added logic:
  ```python
  # Bad — shim hides the real dependency and doubles the maintenance surface
  class DataCurator:
      def curate_commonvoice(self, path: Path) -> CurationResult:
          ...

  # This shim exists only to avoid updating callers — delete it
  def curate_commonvoice(path: Path) -> CurationResult:
      return DataCurator().curate_commonvoice(path)
  ```
  The fix: update the callers to use `DataCurator` directly, delete the
  shim, and keep one path to every behavior.

---

## Guideline 15 — Repository pattern for local and cloud storage

Every external storage dependency (filesystem, S3, DynamoDB, SQLite,
PostgreSQL) is accessed through a Repository or Store interface. This enables
local development without cloud credentials and makes the domain logic
testable without mocking AWS.

The interface is the "port." Each implementation is an "adapter."

### What good looks like — simple Store (Protocol)

```python
# packages/shared/src/shared/store.py
from typing import Protocol


class Store(Protocol):
    def read(self, key: str) -> bytes: ...
    def write(self, key: str, data: bytes) -> None: ...
    def exists(self, key: str) -> bool: ...
```

```python
# packages/shared/src/shared/local_store.py
from pathlib import Path
from shared.store import Store


class LocalStore:
    """Filesystem-backed Store rooted at a directory."""

    def __init__(self, root: str | Path = "."):
        self.root = Path(root)

    def read(self, key: str) -> bytes:
        return (self.root / key).read_bytes()

    def write(self, key: str, data: bytes) -> None:
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def exists(self, key: str) -> bool:
        return (self.root / key).exists()
```

```python
# packages/shared/src/shared/s3_store.py  (needs the `aws` extra of `shared`)
import boto3
from shared.store import Store


class S3Store:
    """Store backed by an S3 bucket and key prefix."""

    def __init__(self, uri: str):
        bucket, _, self.prefix = uri.removeprefix("s3://").partition("/")
        self.bucket = bucket
        self.client = boto3.client("s3")

    def _key(self, key: str) -> str:
        return f"{self.prefix}/{key}" if self.prefix else key

    def read(self, key: str) -> bytes:
        return self.client.get_object(
            Bucket=self.bucket, Key=self._key(key)
        )["Body"].read()

    def write(self, key: str, data: bytes) -> None:
        self.client.put_object(
            Bucket=self.bucket, Key=self._key(key), Body=data
        )

    def exists(self, key: str) -> bool:
        resp = self.client.list_objects_v2(
            Bucket=self.bucket, Prefix=self._key(key), MaxKeys=1
        )
        return bool(resp.get("KeyCount"))
```

### What good looks like — rich Repository (ABC)

For richer data access (CRUD, queries, versioning), use an ABC with typed
methods. Place the ABC, its Pydantic models, and all of its implementations
(local and cloud) in the same domain package. Put each implementation in its
own module.

```python
# packages/processor/src/processor/interfaces/job_status_saver.py
from abc import ABC, abstractmethod
from processor.models.job import MetadataUploadJob


class JobStatusSaver(ABC):
    @abstractmethod
    async def save_job(self, job: MetadataUploadJob) -> None: ...

    @abstractmethod
    async def get_job(self, job_id: str) -> MetadataUploadJob | None: ...

    @abstractmethod
    async def update_job_status(self, job_id: str, status: str) -> None: ...
```

```python
# packages/processor/src/processor/implementations/local_job_status_saver.py
class LocalJobStatusSaver(JobStatusSaver):
    """JSON-file or in-memory implementation for local development."""

    def __init__(self, storage_type: Literal["memory", "file"] = "memory",
                 storage_dir: str | None = None):
        self._memory: dict[str, MetadataUploadJob] = {}
        self.storage_dir = Path(storage_dir or "./job_status")
        ...
```

```python
# packages/processor/src/processor/implementations/dynamodb_job_status_saver.py
class DynamodbJobStatusSaver(JobStatusSaver):
    """DynamoDB implementation for cloud deployment."""

    def __init__(self, table_name: str, region: str = "us-east-1"):
        self.table = boto3.resource("dynamodb", ...).Table(table_name)
        ...
```

### Package layout and optional cloud extras

Local and cloud adapters live in the package that owns the interface. Do not
create an `adapters` package that only mirrors one domain package. The cloud
SDK is an optional extra, so a local-only install needs no `boto3`:

```toml
# packages/processor/pyproject.toml
[project.optional-dependencies]
aws = ["boto3>=1.34"]
```

Import the cloud SDK only in the cloud module. Only the composition root
imports the cloud module.

### The standard local/cloud adapter pairs

| Concern | Local adapter | Cloud adapter |
|---------|--------------|---------------|
| Object/file storage | `LocalStore` (filesystem) | `S3Store` |
| Key-value / document DB | `LocalJobStatusSaver` (JSON files) or `SqliteRepository` | `DynamodbJobStatusSaver` |
| Structured data lookup | JSON file loader | DynamoDB / RDS query |
| Queue / events | In-memory list or local file | SQS / SNS / EventBridge |
| Secret management | `.env` file or local config | AWS Secrets Manager |

### Wiring in the composition root

The composition root selects the implementation based on configuration:

```python
# packages/cli/src/cli/factories.py
def create_store(config: AppConfig) -> Store:
    if config.storage_backend == "s3":
        from shared.s3_store import S3Store
        return S3Store(uri=config.s3_uri)
    from shared.local_store import LocalStore
    return LocalStore(root=config.local_data_dir)
```

For the FastAPI shared-dependencies pattern:

```python
# packages/api/src/api/dependencies.py
def get_job_status_saver(config: ProcessorConfig) -> JobStatusSaver:
    if config.job_status_saver_type == "dynamodb":
        return DynamodbJobStatusSaver(table_name=config.table_name)
    return LocalJobStatusSaver(storage_type="file",
                               storage_dir=config.local_storage_dir)
```

### Rules

- Every **durable application state** access goes through an interface
  (Protocol or ABC). Durable state means data the application persists and
  reads back: job records, results, model artifacts, configuration stores.
- One-shot file imports (reading a user-supplied CSV) and report exports
  (writing a one-time output file) do not require a repository interface.
- The local implementation is the default. It works without cloud
  credentials, without network access, and without infrastructure.
- The cloud implementation is an adapter that the composition root wires in
  when the config says so.
- Domain logic and service-layer code receive the interface type, never a
  concrete `S3Store` or `DynamodbClient`.
- Local implementations should be useful for real work (development, testing,
  demos), not just empty stubs.
- Place the interface, the local implementation, and the cloud
  implementation in the same package. Declare the cloud SDK as an optional
  extra of that package (for example `processor[aws]`).
- Keep a Pydantic model in the package that owns it. Move it to `shared`
  only when three or more packages need it. Small generic interfaces used
  everywhere (for example `Store`) stay in `shared`.
- For tests, inject the local implementation or a mock. Never call AWS in
  unit tests.

### Common violations

- Calling `boto3.client("s3")` directly in domain code.
- No local fallback — the code only works with cloud credentials.
- An interface that exists but the composition root hard-codes the cloud
  implementation.
- A separate `adapters` package that only mirrors one domain package. It
  forces that package's Pydantic models into `shared` or creates a
  dependency from `adapters` to the domain package.
- A hard `boto3` dependency on a package that also serves local-only use.
- Tests that require `moto` or `localstack` for every test run. Prefer the
  local adapter for unit tests; reserve cloud mocks for integration tests.

---

## Guideline 16 — Standard data and docs organization

Every repo uses a consistent top-level directory structure for data and
documentation. The `data/` directory follows a standard taxonomy. Every
versioned artifact (model weights, eval results, datasets) includes a
version identifier so runs are reproducible.

### `data/` directory (repo root)

```
data/
  raw/              # unprocessed inputs (gitignored if large)
  processed/        # transformed or cleaned data
  datasets/         # curated datasets ready for training or eval
  models/           # model artifacts and weights (gitignored)
  results/          # outputs from pipeline and eval runs
  prompts/          # prompt templates (if LLM-based)
  schema/           # JSON schemas, validation specs
  cache/            # runtime cache (gitignored)
```

Not every project needs every subdirectory. Use only the ones that apply.
Add a `.gitkeep` file in tracked empty directories so the structure survives
cloning.

### Versioning convention

Every artifact that changes over time gets a versioned subdirectory. Use a
consistent naming scheme so it is clear which version produced which result.

**Model artifacts:**

```
data/models/
  nllb-unterm-lora/
    v1/                     # first trained version
    v2/                     # retrained with new data
  seamless-m4t-v2/
    v1/
```

Name the version directory `v1`, `v2`, etc. When a model version is tied
to a specific training run, include the date:
`v3-2026-12-15/`.

**Eval results:**

```
data/results/
  eval-2026-12-10/          # eval run with date
    scores.json
    report.md
    config.yaml             # the config that produced this run
  eval-2026-12-15/
    scores.json
    report.md
    config.yaml
  ablation/
    v1-baseline/
    v2-larger-context/
```

Always include the config or a reference to the commit that produced the
run. Without it the result is not reproducible.

**Datasets:**

```
data/datasets/
  training-v1/              # versioned training set
  training-v2/              # updated with new samples
  eval-golden/              # stable eval set (rarely changes)
  eval-golden-v2/           # when it does change, version it
```

**Naming rules for versioned directories:**

| Artifact | Naming pattern | Examples |
|----------|---------------|----------|
| Model weights | `<model-name>/v<N>` or `<model-name>/v<N>-<YYYY-MM-DD>` | `nllb/v2`, `kokoro/v1-2026-11-01` |
| Eval results | `eval-<YYYY-MM-DD>` or `<experiment-name>/v<N>` | `eval-2026-12-15`, `ablation/v2` |
| Datasets | `<purpose>-v<N>` | `training-v1`, `eval-golden-v2` |
| Experiment sweeps | `sweep-<YYYY-MM-DD>` or `<sweep-name>/` | `sweep-2026-12-10` |

### `docs/` directory (repo root)

```
docs/
  INDEX.md              # documentation entry point — links to everything
  adr/                  # Architecture Decision Records
  architecture/         # system design diagrams, data flow
  getting-started/      # quickstart guides, setup instructions
  developer-guides/     # how-to guides for contributors
  deployment/           # infra setup, configuration, troubleshooting
  research/             # research notes, papers, experiment logs
  assets/               # images, diagrams referenced by docs
```

### Test data

Test data lives inside each package member at `tests/data/`, not in the
root `data/` directory. This keeps test fixtures close to the tests that
use them and avoids polluting the project-level data directory.

```
packages/
  processor/
    tests/
      data/             # test fixtures for this package
        sample_input.json
        expected_output.json
```

### Rules

- Every repo has a `docs/` directory with an `INDEX.md` entry point.
- Use `data/` for project-level data. Use `tests/data/` within each package
  for test fixtures.
- Version every artifact that changes over time: model weights, eval results,
  datasets, experiment sweeps. Use `v<N>` or `<YYYY-MM-DD>` naming.
- Always save the config alongside the result. A result without its config
  is not reproducible.
- Gitignore large data files, model weights, and cache directories. Track
  schemas, prompt templates, and small config files.
- Do not put code in `data/` or `docs/`. Scripts live in `scripts/` or in
  a package.

### Common violations

- Documentation scattered across the repo root as loose Markdown files.
- Test data mixed into `data/` at the root instead of in `tests/data/`
  within each package.
- No `INDEX.md` — a contributor cannot find the right document.
- Eval results dumped with no version or date — impossible to tell which
  model or config produced them.
- Model weights saved with no version directory — overwritten on each
  training run with no history.
- Dataset updated in place with no version — cannot reproduce earlier
  training runs.

---

## Checklist for auditing a codebase

Use this checklist when you review or restructure a project.

Mark each item **PASS**, **PARTIAL**, **FAIL**, or **N/A**. Use **N/A** when
the item does not apply (e.g. no cloud storage means items 21–25 are N/A).
Use **PARTIAL** when adoption is mixed across the codebase.

1. [ ] Root `pyproject.toml` declares a uv workspace with members in a named
       subdirectory (`packages/*`, `projects/*`, `libs/*`, or similar).
2. [ ] Every member uses src-layout with Hatchling build backend and
       `[tool.uv] package = true`.
3. [ ] A `shared` package exists and holds types, config, enums, and
       lightweight shared utilities.
4. [ ] Pluggable components define ABC or Protocol interfaces in shared/domain.
5. [ ] Concrete implementations live in separate packages (especially models).
6. [ ] A single composition root wires all dependencies via constructor injection.
7. [ ] Layers are respected: shared -> domain -> handlers -> infra.
8. [ ] Handlers are thin: parse, wire, delegate, format.
9. [ ] Configuration uses Pydantic BaseModel with YAML loading and StrEnum.
10. [ ] All imports are absolute. `__init__.py` re-exports with `__all__`.
11. [ ] Tests live in `packages/<member>/tests/` and mirror src structure.
12. [ ] Python >= 3.12 with modern type hints throughout.
13. [ ] ruff, mypy, and pre-commit are configured.
14. [ ] No flat scripts at the repo root (except a thin workspace `pyproject.toml`).
15. [ ] No raw dictionaries used as configuration between modules.
16. [ ] No ML logic in handler packages.
17. [ ] No handler/API logic in model packages.
18. [ ] `uv run` is the only way to invoke Python tooling.
19. [ ] Stateful behavior and dependency coordination live in classes.
20. [ ] No modules with many unrelated functions. Split by concern.
21. [ ] Every external storage access goes through a Repository or Store interface.
22. [ ] A local adapter exists for every cloud adapter (S3, DynamoDB, etc.), in the same package, with the cloud SDK as an optional extra.
23. [ ] The composition root selects local vs cloud based on configuration.
24. [ ] Domain code never imports `boto3` or cloud SDKs directly.
25. [ ] Unit tests use local adapters or mocks, never real cloud calls.
26. [ ] Composition is preferred over inheritance. Inheritance depth is at
       most 2 levels (interface → concrete).
27. [ ] Every workspace member has a `README.md` with Public API, Key
       Modules, and Used By sections.
28. [ ] All public interfaces are importable from the package root or one
       level deep. No deep import chains.
29. [ ] The repo has a `docs/` directory with an `INDEX.md` entry point.
30. [ ] Packages with 10+ modules are split into domain-driven subdirectories.
31. [ ] Project-level data lives in `data/` with the standard taxonomy
       (raw, processed, datasets, models, results, prompts, schema, cache).
32. [ ] Model weights, eval results, datasets, and experiment sweeps use
       versioned subdirectories (`v<N>` or `<YYYY-MM-DD>`).
33. [ ] Every result directory includes the config that produced it.

---

## Reference repos

These repos on this system exemplify the patterns above. Use them as
reference when applying this skill.

| Repo | Key pattern demonstrated |
|------|------------------------|
| `arcyber-genaiic` | Full monorepo: shared types, model factory, eval, app, protocols |
| `un-translate` | 12-package workspace: ABC interfaces, composition root, layered config |
| `uhg-claims` | Composition root (`factories.py`), component registry, ABC base class, service layer |
| `STT-TTS-Model-Eval` | Model packages under `packages/models/`, Protocol interfaces, SageMaker handlers |
| `OCR-Model-Eval` | Model handler pattern (`model_fn`/`predict_fn`), model-per-package isolation |
| `Speech-To-Speech-Exploration` | Training/eval/data_manager/infra split, ADR practice |
| `QuickGen-LLM-Eval` | Small workspace: eval + judge packages, Click CLI, Pydantic config |
| `HS-One` | API + AI gateway + wakeword ML + infra, Protocol for audio transforms, domain-driven subdirectories (augment/, data/, features/, train/) |
| `metadata-harmonization` | FastAPI Depends, interface/implementation split, local/DynamoDB/S3 dual adapters |
| `DHS-CBP-Unissant` | Composition over inheritance (Extractor + ExtractionEngine Protocol), BaseEnricher ABC with shared helpers, EnricherFactory, package READMEs with Public API sections |
| `custom-wakeword-model` | Domain-driven subdirectories, `__init__.py` with `__all__` re-exports |

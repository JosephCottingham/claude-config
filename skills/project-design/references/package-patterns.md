# Package Patterns

## Standard Package Structure

Every Python package follows this structure:

```
package-name/
├── pyproject.toml            # Package configuration
├── README.md                 # Package documentation
├── src/
│   └── package_name/         # Source code (note: underscore, not hyphen)
│       ├── __init__.py
│       ├── cli.py           # CLI entry point (if applicable)
│       ├── config.py        # Configuration loading
│       └── *.py             # Module files
├── tests/                    # Test directory (mirrors src structure)
│   ├── __init__.py
│   └── package_name/
│       ├── __init__.py
│       └── test_*.py        # Test files
└── config.yaml              # Package-specific config (optional)
```

## pyproject.toml Patterns

### Basic Template

```toml
[project]
name = "package-name"                    # Kebab-case
version = "0.1.0"
description = "Brief description of the package"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "dependency>=1.0.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/package_name"]          # Snake_case directory
```

### With CLI Entry Point

```toml
[project]
name = "package-name"
version = "0.1.0"
description = "Package with CLI tool"
requires-python = ">=3.12"
dependencies = [
    "click>=8.1.0",                      # CLI framework
]

[project.scripts]
package-name = "package_name.cli:main"   # Command name and entry point

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### With Workspace Dependencies

```toml
[project]
name = "eval"
version = "0.1.0"
description = "Evaluation package"
requires-python = ">=3.12"
dependencies = [
    "click>=8.1.0",
    "pydantic>=2.0.0",
    "extractor",                         # Workspace dependency
    "shared",                            # Workspace dependency
]

[tool.uv.sources]
extractor = { workspace = true }         # Mark as workspace package
shared = { workspace = true }

[project.scripts]
eval = "eval.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/eval"]
```

### ML/Inference Package

```toml
[project]
name = "ml-inference"
version = "0.1.0"
description = "ML inference package for SageMaker"
requires-python = ">=3.12"
dependencies = [
    "torch>=2.0.0",
    "transformers>=4.50.0",
    "pillow>=10.0.0",
    "pydantic>=2.5.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Infrastructure Package

```toml
[project]
name = "infra"
version = "0.1.0"
description = "AWS CDK infrastructure"
requires-python = ">=3.12"
dependencies = [
    "aws-cdk-lib>=2.115.0",
    "constructs>=10.3.0",
    "pydantic>=2.5.0",
    "pyyaml>=6.0.0",
    "boto3>=1.34.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## CLI Patterns

### Using Click

```python
"""CLI for package-name."""

import click
from pathlib import Path


@click.group()
def main() -> None:
    """Package-name CLI tool."""
    pass


@main.command()
@click.option("--input", "-i", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--output", "-o", required=True, type=click.Path(path_type=Path))
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
def process(input: Path, output: Path, verbose: bool) -> None:
    """Process input file and save to output."""
    if verbose:
        click.echo(f"Processing {input}...")

    # Implementation here

    click.echo(f"Saved to {output}")


@main.command()
@click.argument("config_path", type=click.Path(exists=True, path_type=Path))
def run(config_path: Path) -> None:
    """Run processing with config file."""
    # Implementation here
    pass


if __name__ == "__main__":
    main()
```

### CLI Best Practices

1. Use Click for argument parsing
2. Provide both short and long option names
3. Use `Path` type for file paths
4. Include `--help` descriptions for all commands
5. Use type hints
6. Add verbose/quiet options for logging control
7. Return proper exit codes (0 for success, non-zero for errors)

### Running CLI Tools

```bash
# Using uv run (recommended)
uv run package-name --help
uv run package-name process -i input.txt -o output.txt

# After installation
package-name --help
```

## Configuration Loading Patterns

### config.py Pattern

```python
"""Configuration loading for package-name."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel


class PackageConfig(BaseModel):
    """Configuration for package-name."""

    setting1: str
    setting2: int
    setting3: list[str] | None = None

    @classmethod
    def from_yaml(cls, path: Path) -> "PackageConfig":
        """Load configuration from YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PackageConfig":
        """Load configuration from dictionary."""
        return cls(**data)


def load_config(config_path: Path | None = None) -> PackageConfig:
    """Load configuration with fallback to default location."""
    if config_path is None:
        # Default to package directory
        config_path = Path(__file__).parent / "config.yaml"

    return PackageConfig.from_yaml(config_path)
```

### Infrastructure Config Pattern

```python
"""Configuration loading for infrastructure."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class EndpointConfig(BaseModel):
    """SageMaker endpoint configuration."""

    model_id: str
    instance_type: str
    min_instance_count: int = Field(ge=0)
    max_instance_count: int = Field(ge=1)
    scale_in_cooldown_seconds: int = Field(default=600, ge=0)
    scale_out_cooldown_seconds: int = Field(default=60, ge=0)
    volume_size_gb: int = Field(ge=1)
    endpoint_name: str | None = None


class InfraConfig(BaseModel):
    """Infrastructure configuration for an environment."""

    qwen3_endpoint: EndpointConfig | None = None
    # Add other endpoint/resource configs here


def load_infra_config(environment: str, config_dir: Path | None = None) -> InfraConfig:
    """Load infrastructure config for specified environment."""
    if config_dir is None:
        # Default to root config directory
        config_dir = Path(__file__).parent.parent.parent.parent / "config"

    config_path = config_dir / "infra.yaml"

    with open(config_path) as f:
        all_configs = yaml.safe_load(f)

    env_config = all_configs.get(environment)
    if env_config is None:
        raise ValueError(f"Environment '{environment}' not found in {config_path}")

    return InfraConfig(**env_config)
```

### Pydantic Best Practices

**CRITICAL RULE: Always use Pydantic models, never bare dicts.**

Pydantic provides type validation, serialization, and clear schemas. Using bare dicts loses all these benefits and makes code harder to maintain.

#### When to Use Pydantic Models

**ALWAYS use Pydantic for:**
- Configuration loading (from YAML, JSON, environment variables)
- API request/response models
- Data schemas and validation
- Function parameters that are complex objects
- Return types that contain multiple fields

**Example - CORRECT:**
```python
from pydantic import BaseModel

class UserData(BaseModel):
    """User data schema."""

    name: str
    email: str
    age: int | None = None

def process_user(user: UserData) -> UserData:
    """Process user data."""
    # Type-safe, validated, clear schema
    return UserData(name=user.name.upper(), email=user.email, age=user.age)
```

**Example - INCORRECT:**
```python
def process_user(user: dict) -> dict:
    """Process user data."""
    # No validation, no type safety, unclear schema
    return {"name": user["name"].upper(), "email": user["email"], "age": user.get("age")}
```

#### When dict is Acceptable

Use bare `dict` ONLY for:
- Intermediate JSON serialization (e.g., `model.model_dump()`)
- Truly dynamic key-value stores where keys are unknown
- Direct JSON parsing before converting to Pydantic model

**Example - Acceptable dict usage:**
```python
def save_to_json(data: BaseModel, path: Path) -> None:
    """Save Pydantic model to JSON file."""
    with open(path, "w") as f:
        # dict here is just for JSON serialization
        json.dump(data.model_dump(), f)
```

#### YAML Configuration with Pydantic

Always load YAML configs into Pydantic models:

```python
import yaml
from pathlib import Path
from pydantic import BaseModel, Field

class DatabaseConfig(BaseModel):
    """Database configuration."""

    host: str
    port: int = Field(ge=1, le=65535)
    username: str
    password: str

class AppConfig(BaseModel):
    """Application configuration."""

    database: DatabaseConfig
    debug: bool = False
    log_level: str = "INFO"

    @classmethod
    def from_yaml(cls, path: Path) -> "AppConfig":
        """Load configuration from YAML file.

        Args:
            path: Path to YAML configuration file

        Returns:
            Validated configuration

        Raises:
            ValidationError: If configuration is invalid
        """
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)  # Pydantic validates on instantiation

# Usage
config = AppConfig.from_yaml(Path("config.yaml"))
print(config.database.host)  # Type-safe access
```

#### Environment Variables with pydantic-settings

For environment-based configuration, use `pydantic-settings`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Application settings from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Automatically loaded from environment variables
    database_url: str
    api_key: str
    debug: bool = False

settings = Settings()  # Loads from .env or environment
```

#### Benefits of Pydantic

1. **Type Validation** - Catches errors at instantiation
2. **Clear Schemas** - Self-documenting data structures
3. **IDE Support** - Autocomplete and type checking
4. **Serialization** - Easy JSON/dict conversion with `model_dump()`
5. **Validation Rules** - Use `Field()` for constraints (min, max, regex, etc.)
6. **Nested Models** - Compose complex configurations
7. **Default Values** - Clear and type-safe defaults

### Logging Best Practices with Loguru

**CRITICAL RULE: Always use loguru for logging, never Python's standard logging module.**

Loguru provides a simple, powerful logging API without the configuration complexity of Python's standard logging.

#### Why Loguru

1. **Simple API** - Just `from loguru import logger` and start logging
2. **No Configuration** - Works out of the box with sensible defaults
3. **Structured Logging** - Automatic context and exception tracking
4. **File Rotation** - Built-in rotation, retention, and compression
5. **Exception Catching** - `@logger.catch` decorator for automatic exception logging
6. **Better Formatting** - Readable, colorized output by default

#### Basic Usage

```python
"""Simple loguru usage."""

from loguru import logger

# Basic logging
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical message")

# With context
logger.info("Processing request", request_id="abc123", user_id="user456")

# Exception logging
try:
    result = risky_operation()
except Exception as e:
    logger.exception("Operation failed")  # Automatically logs full traceback
```

#### Automatic Exception Catching

```python
"""Use @logger.catch for automatic exception logging."""

from loguru import logger

@logger.catch
def process_data(data: dict) -> dict:
    """Process data with automatic exception logging."""
    # If any exception occurs, it will be automatically logged
    result = transform(data)
    return result
```

#### File Logging with Rotation

```python
"""Configure file logging with rotation and retention."""

from loguru import logger

# Remove default handler
logger.remove()

# Add file handler with rotation
logger.add(
    "logs/app.log",
    rotation="500 MB",      # Rotate when file reaches 500MB
    retention="10 days",    # Keep logs for 10 days
    compression="zip",      # Compress rotated logs
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    level="INFO",
)

# Add console handler for development
logger.add(
    lambda msg: print(msg, file=sys.stderr),
    format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | <cyan>{message}</cyan>",
    level="DEBUG",
)
```

#### Structured Logging

```python
"""Use structured logging for better analysis."""

from loguru import logger

# Log with structured context
logger.bind(
    request_id="abc123",
    user_id="user456",
).info("Processing request")

# Serialize to JSON for log aggregation
logger.add(
    "logs/app.json",
    serialize=True,  # Output as JSON
)

logger.info(
    "Request processed",
    duration_ms=123.45,
    status_code=200,
    endpoint="/api/v1/predict",
)
```

#### CLI Logging Pattern

```python
"""Configure logging for CLI applications."""

import click
from loguru import logger

@click.command()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
def main(verbose: bool) -> None:
    """CLI application with configurable logging."""
    # Configure logging based on verbosity
    log_level = "DEBUG" if verbose else "INFO"

    logger.remove()  # Remove default handler
    logger.add(
        lambda msg: click.echo(msg, err=True),
        level=log_level,
        format="<level>{level}</level> | {message}",
    )

    logger.info("Starting application")
    # Application logic here
```

#### Don't Use Standard Logging

**INCORRECT:**
```python
import logging

# Don't do this!
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info("Message")
```

**CORRECT:**
```python
from loguru import logger

# Always use loguru
logger.info("Message")
```

## Module Organization

### Small Packages (< 1000 lines)
Keep all code in a few files:

```
src/package_name/
├── __init__.py
├── cli.py              # CLI entry point
├── config.py           # Configuration
├── core.py             # Main logic
└── utils.py            # Utilities
```

### Medium Packages (1000-5000 lines)
Organize by functionality:

```
src/package_name/
├── __init__.py
├── cli.py
├── config.py
├── models.py           # Data models/schemas
├── processing.py       # Core processing logic
├── storage.py          # File/S3 operations
├── api.py             # API client (if applicable)
└── utils.py
```

### Large Packages (> 5000 lines)
Use submodules:

```
src/package_name/
├── __init__.py
├── cli.py
├── config.py
├── models/             # Data models
│   ├── __init__.py
│   ├── input.py
│   └── output.py
├── processing/         # Processing logic
│   ├── __init__.py
│   ├── extractor.py
│   └── transformer.py
├── storage/            # Storage operations
│   ├── __init__.py
│   ├── s3.py
│   └── local.py
└── utils/
    ├── __init__.py
    ├── image.py
    └── text.py
```

## Common Patterns by Package Type

### Evaluation Package Structure

```
eval/
├── pyproject.toml
├── README.md
├── config.yaml              # Evaluation configuration
├── src/eval/
│   ├── __init__.py
│   ├── cli.py              # Main CLI
│   ├── config.py           # Config loading
│   ├── evaluator.py        # Main evaluation orchestrator
│   ├── ground_truth.py     # Ground truth loading
│   ├── metrics.py          # Metric calculations
│   ├── reporter.py         # Report generation
│   └── visualizer.py       # Visualization generation
└── tests/
    └── eval/
        ├── test_evaluator.py
        ├── test_metrics.py
        └── test_reporter.py
```

### Data Utility Package Structure

```
data-util/
├── pyproject.toml
├── README.md
├── src/data_util/
│   ├── __init__.py
│   ├── cli.py              # CLI with subcommands
│   ├── config.py
│   ├── download.py         # Data downloading
│   ├── convert.py          # Format conversion
│   ├── augment.py          # Data augmentation
│   └── validate.py         # Data validation
└── tests/
    └── data_util/
```

### ML Package Structure

```
ml-package/
├── pyproject.toml
├── README.md
├── src/ml_package/
│   ├── __init__.py
│   ├── model.py            # Model loading/initialization
│   ├── inference.py        # Inference logic
│   ├── preprocessing.py    # Input preprocessing
│   ├── postprocessing.py   # Output postprocessing
│   └── schemas.py          # Input/output schemas
└── tests/
    └── ml_package/
```

## Testing Structure

Tests mirror the source structure with `test_` prefix:

```
src/package_name/
├── core.py
├── processing.py
└── utils.py

tests/package_name/
├── test_core.py
├── test_processing.py
└── test_utils.py
```

## Common Dependencies

**Note:** These are the PREFERRED libraries for this stack. Always use these unless there's a compelling reason not to.

### Core Dependencies
- `pydantic>=2.5.0` - Data validation and schemas (ALWAYS use over bare dicts)
- `pyyaml>=6.0.0` - YAML configuration
- `loguru>=0.7.0` - Structured logging (PREFERRED over standard logging)
- `click>=8.1.0` - CLI framework

### ML Dependencies (PREFERRED)
- `torch>=2.0.0` - PyTorch (PREFERRED ML framework)
- `transformers>=4.50.0` - HuggingFace transformers (PREFERRED for transformers)
- `pillow>=10.0.0` - Image processing

### AWS Dependencies (PREFERRED)
- `boto3>=1.34.0` - AWS SDK for general AWS services
- `strands-agents>=0.1.0` - AWS Strands Agents for LLM orchestration (PREFERRED over LangChain/LlamaIndex)
- `aws-cdk-lib>=2.115.0` - CDK for infrastructure (infrastructure packages only)

### Data Processing
- `pandas>=2.0.0` - Data manipulation
- `numpy>=1.24.0` - Numerical computing
- `opencv-python>=4.8.0` - Computer vision

### Testing
- `pytest>=8.0.0` - Testing framework
- `pytest-cov>=4.1.0` - Coverage reporting

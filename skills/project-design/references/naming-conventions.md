# Naming Conventions

## Python Naming Standards (PEP 8)

### Package Names
- Use lowercase with hyphens for package names in `pyproject.toml`
- Use lowercase with underscores for Python module directories
- Keep names short but descriptive

Examples:
```
pyproject.toml:  name = "ml-inference"
Directory:       src/ml_inference/
Import:          from ml_inference import ...
```

### Module Names
- Use lowercase with underscores: `module_name.py`
- Keep names descriptive and focused

Examples:
- `config.py` - Configuration loading
- `inference.py` - Inference logic
- `ground_truth.py` - Ground truth handling
- `api_client.py` - API client implementation

### Class Names
- Use PascalCase: `ClassName`
- Be descriptive and specific

Examples:
```python
class ImageProcessor:
    """Process images for ML inference."""

class EvaluationMetrics:
    """Calculate and store evaluation metrics."""

class SageMakerEndpoint:
    """CDK construct for SageMaker endpoint."""
```

### Function and Method Names
- Use lowercase with underscores: `function_name()`
- Use verb-noun pairs when possible
- Be descriptive about what the function does

Examples:
```python
def load_config(path: Path) -> Config:
    """Load configuration from file."""

def process_image(image: Image) -> ProcessedImage:
    """Process image for inference."""

def calculate_metrics(predictions: list, ground_truth: list) -> dict:
    """Calculate evaluation metrics."""
```

### Variable Names
- Use lowercase with underscores: `variable_name`
- Be descriptive but concise
- Avoid single-letter names except in loops or math expressions

Examples:
```python
input_path = Path("data/input.txt")
model_config = load_config(config_path)
prediction_results = model.predict(inputs)

# Acceptable single letters in specific contexts
for i, item in enumerate(items):
    ...

x, y = calculate_coordinates()
```

### Constants
- Use UPPERCASE with underscores: `CONSTANT_NAME`
- Define at module level

Examples:
```python
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30
API_BASE_URL = "https://api.example.com"
```

### Private/Internal Names
- Prefix with single underscore: `_internal_name`
- Use for internal implementation details

Examples:
```python
def _validate_input(data: dict) -> bool:
    """Internal validation function."""

class APIClient:
    def __init__(self):
        self._session = requests.Session()
        self._base_url = "https://api.example.com"

    def _make_request(self, endpoint: str) -> dict:
        """Internal method for making requests."""
```

## Type Hints

### Modern Type Hints (Python 3.10+)
Use built-in generic types, not typing module equivalents:

```python
# CORRECT (Python 3.10+)
def process_items(items: list[str]) -> dict[str, int]:
    result: dict[str, int] = {}
    optional_value: str | None = None
    return result

# INCORRECT (old style)
from typing import List, Dict, Optional

def process_items(items: List[str]) -> Dict[str, int]:
    result: Dict[str, int] = {}
    optional_value: Optional[str] = None
    return result
```

### Common Type Patterns

```python
from pathlib import Path
from typing import Any

# Basic types
def get_count() -> int: ...
def get_name() -> str: ...
def is_valid() -> bool: ...

# Collections
def get_items() -> list[str]: ...
def get_mapping() -> dict[str, int]: ...
def get_unique() -> set[str]: ...

# Optional values (use | None, not Optional)
def find_item(name: str) -> Item | None: ...

# Union types (use |, not Union)
def parse_value(value: str | int) -> float: ...

# Callables
from collections.abc import Callable

def apply_function(func: Callable[[int], str]) -> None: ...

# Any for truly dynamic types
def process_json(data: dict[str, Any]) -> Any: ...

# Path for file paths
def read_file(path: Path) -> str: ...
```

## File and Directory Names

### Python Files
- Use lowercase with underscores
- Be descriptive about content

Examples:
- `inference.py`
- `ground_truth.py`
- `api_client.py`
- `sagemaker_endpoint.py`

### Test Files
- Prefix with `test_`
- Mirror the name of the file being tested

Examples:
- `test_inference.py` tests `inference.py`
- `test_config.py` tests `config.py`

### Configuration Files
- Use lowercase with hyphens or underscores
- Use `.yaml` extension for YAML files

Examples:
- `config.yaml`
- `infra.yaml`
- `model-config.yaml`

### Directories
- Python package directories: lowercase with underscores
- Data directories: lowercase, descriptive
- Frontend directories: lowercase with hyphens (following JavaScript conventions)

Examples:
```
src/ml_inference/
data/raw/
data/processed/
frontend/src/
frontend/components/
```

## AWS Resource Names

### CDK Stack Names
- Use PascalCase
- Include purpose and environment (if applicable)

Examples:
```python
class Qwen3Stack(Stack):
    """Stack for Qwen3 ML infrastructure."""

class DataPipelineStack(Stack):
    """Stack for data processing pipeline."""

class WebAppStack(Stack):
    """Stack for web application hosting."""
```

### CDK Construct Names
- Use PascalCase for class names
- Use kebab-case for CDK construct IDs

Examples:
```python
class SageMakerEndpoint(Construct):
    def __init__(self, scope: Construct, id: str, ...):
        super().__init__(scope, id)

        # Construct IDs use kebab-case
        bucket = s3.Bucket(self, "model-artifacts-bucket")
        endpoint = sagemaker.CfnEndpoint(self, "ml-endpoint")
```

### AWS Resource Naming
Follow AWS naming conventions with prefixes/suffixes:

Examples:
```python
# S3 Buckets: lowercase with hyphens
bucket_name = "project-model-artifacts-dev"

# Lambda Functions: PascalCase or kebab-case
function_name = "DataProcessingFunction"
function_name = "data-processing-function"

# SageMaker Endpoints: kebab-case
endpoint_name = "qwen3-vl-dev-endpoint"

# IAM Roles: PascalCase with purpose
role_name = "SageMakerExecutionRole"
```

## Project and Package Names

### Repository Name
- Use kebab-case
- Be descriptive about project purpose

Examples:
- `dhs-cbp-extraction`
- `ml-document-processor`
- `data-pipeline-system`

### Package Names in Monorepo
Follow domain/purpose naming:

Examples:
- `shared` - Shared utilities
- `extractor` - Entity extraction
- `ml-inference` - ML inference runtime
- `eval` - Evaluation system
- `data-util` - Data utilities
- `backend` - FastAPI backend
- `infra` - Infrastructure

### Frontend Directory
- Use `frontend/` at repository root
- Not inside `packages/`

## CLI Command Names

### Command Names
- Use kebab-case matching package name
- Use verb-noun subcommands

Examples:
```bash
# Package name becomes command name
uv run eval --help
uv run data-util --help

# Subcommands use verb-noun pattern
uv run eval run --config config.yaml
uv run data-util download --source s3
uv run data-util convert --format json
```

### CLI Definition
```python
import click

@click.group()
def main() -> None:
    """Data utility CLI."""

@main.command()
def download() -> None:
    """Download data from source."""

@main.command()
def convert() -> None:
    """Convert data format."""
```

## Import Organization

Follow this order:
1. Standard library imports
2. Third-party imports
3. Local/workspace imports

Use absolute imports, not relative:

```python
# Standard library
from pathlib import Path
from typing import Any

# Third-party
import boto3
import click
from pydantic import BaseModel

# Local workspace packages
from shared.utils import setup_logging
from extractor.models import ExtractionResult

# Current package
from ml_inference.config import load_config
from ml_inference.preprocessing import preprocess_image
```

## Documentation Strings

### Module Docstrings
```python
"""Short one-line description of module.

Longer description if needed, explaining purpose and key components.
"""
```

### Function Docstrings
```python
def process_image(image: Image, config: Config) -> ProcessedImage:
    """Process image according to configuration.

    Args:
        image: Input image to process
        config: Processing configuration

    Returns:
        Processed image ready for inference

    Raises:
        ValueError: If image is invalid or config is malformed
    """
```

### Class Docstrings
```python
class ImageProcessor:
    """Process images for ML inference.

    This class handles image preprocessing including resizing,
    normalization, and format conversion.

    Attributes:
        config: Processing configuration
        target_size: Target image dimensions
    """
```

## Comments

### When to Comment
- Explain WHY, not WHAT
- Document non-obvious business logic
- Explain complex algorithms
- Note important constraints or assumptions

### When NOT to Comment
- Don't state the obvious
- Don't repeat what code clearly shows
- Don't leave commented-out code

Examples:
```python
# GOOD: Explains why
# Scale to zero after 10 minutes to save costs during development
min_instance_count = 0

# Wait for model upload to complete before creating endpoint
endpoint.node.add_dependency(code_build)

# BAD: States the obvious
# Increment counter by 1
counter += 1

# Create a list
items = []
```

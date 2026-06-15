# Evaluation Package Patterns

## Purpose

Evaluation packages assess the performance of ML/AI processing packages by:
- Running inference on test datasets
- Comparing predictions against ground truth
- Calculating performance metrics
- Generating reports and visualizations
- Tracking performance over time

## Package Structure

```
eval/
├── pyproject.toml              # Dependencies include ML package being evaluated
├── README.md
├── config.yaml                 # Evaluation configuration
├── src/eval/
│   ├── __init__.py
│   ├── cli.py                 # CLI for running evaluations
│   ├── config.py              # Config loading
│   ├── evaluator.py           # Main evaluation orchestrator
│   ├── ground_truth.py        # Ground truth data loading
│   ├── metrics.py             # Metric calculations
│   ├── reporter.py            # Report generation
│   └── visualizer.py          # Visualization generation
├── tests/
│   └── eval/
│       ├── test_evaluator.py
│       ├── test_metrics.py
│       └── test_reporter.py
└── data/                       # Optional: Small test datasets
    └── samples/
```

## pyproject.toml

```toml
[project]
name = "eval"
version = "0.1.0"
description = "Evaluation package for ML model performance assessment"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "click>=8.1.0",
    "pillow>=11.0.0",
    "pydantic>=2.0.0",
    "pyyaml>=6.0.0",
    "loguru>=0.7.0",
    "pandas>=2.0.0",
    "matplotlib>=3.7.0",
    "seaborn>=0.12.0",
    "tqdm>=4.66.0",
    "extractor",                # ML package being evaluated
    "shared",                   # Shared utilities
]

[tool.uv.sources]
extractor = { workspace = true }
shared = { workspace = true }

[project.scripts]
eval = "eval.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/eval"]
```

## Configuration

### config.yaml

```yaml
# Evaluation dataset configuration
dataset:
  # S3 location or local path
  source: s3://ml-data/evaluation/dataset-v1/
  # Ground truth file
  ground_truth: ground_truth.jsonl

# Model/endpoint to evaluate
model:
  # SageMaker endpoint name or local model path
  endpoint_name: qwen3-vl-dev-endpoint
  # Optional: Model version/identifier
  version: v1.0.0

# Evaluation settings
evaluation:
  # Batch size for inference
  batch_size: 10
  # Maximum samples to evaluate (null = all)
  max_samples: null
  # Random seed for reproducibility
  seed: 42

# Output settings
output:
  # Directory for results
  results_dir: data/evaluation-results/
  # Save individual predictions
  save_predictions: true
  # Generate visualizations
  generate_plots: true

# Metrics to calculate
metrics:
  - accuracy
  - precision
  - recall
  - f1_score
  - confusion_matrix
```

## CLI Interface

### cli.py

```python
"""Evaluation CLI."""

from pathlib import Path

import click
from loguru import logger

from eval.config import load_config
from eval.evaluator import Evaluator


@click.group()
def main() -> None:
    """Evaluation CLI for ML model assessment."""
    pass


@main.command()
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True, path_type=Path),
    default="config.yaml",
    help="Path to configuration file",
)
@click.option(
    "--output-dir",
    "-o",
    type=click.Path(path_type=Path),
    help="Override output directory from config",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    help="Enable verbose logging",
)
def run(config: Path, output_dir: Path | None, verbose: bool) -> None:
    """Run evaluation on configured dataset.

    Example:
        eval run --config config.yaml --output-dir results/
    """
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    logger.remove()
    logger.add(lambda msg: click.echo(msg, err=True), level=log_level)

    # Load configuration
    eval_config = load_config(config)
    if output_dir:
        eval_config.output.results_dir = output_dir

    # Run evaluation
    evaluator = Evaluator(eval_config)
    results = evaluator.evaluate()

    # Display summary
    click.echo("\n" + "=" * 50)
    click.echo("Evaluation Results")
    click.echo("=" * 50)
    click.echo(f"Total samples: {results.total_samples}")
    click.echo(f"Accuracy: {results.metrics.accuracy:.4f}")
    click.echo(f"Precision: {results.metrics.precision:.4f}")
    click.echo(f"Recall: {results.metrics.recall:.4f}")
    click.echo(f"F1 Score: {results.metrics.f1_score:.4f}")
    click.echo(f"\nResults saved to: {eval_config.output.results_dir}")


@main.command()
@click.argument("results_dir", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--format",
    "-f",
    type=click.Choice(["html", "pdf", "markdown"]),
    default="html",
    help="Report format",
)
def report(results_dir: Path, format: str) -> None:
    """Generate report from evaluation results.

    Example:
        eval report results/ --format html
    """
    from eval.reporter import ReportGenerator

    generator = ReportGenerator(results_dir)
    output_path = generator.generate(format=format)
    click.echo(f"Report generated: {output_path}")


@main.command()
@click.argument("results_dir", type=click.Path(exists=True, path_type=Path))
def visualize(results_dir: Path) -> None:
    """Generate visualizations from evaluation results.

    Example:
        eval visualize results/
    """
    from eval.visualizer import Visualizer

    visualizer = Visualizer(results_dir)
    visualizer.generate_all()
    click.echo(f"Visualizations saved to: {results_dir}/plots/")


if __name__ == "__main__":
    main()
```

## Core Components

### evaluator.py

```python
"""Main evaluation orchestrator."""

from pathlib import Path

from loguru import logger
from pydantic import BaseModel
from tqdm import tqdm

from eval.config import EvalConfig
from eval.ground_truth import GroundTruthLoader
from eval.metrics import MetricsCalculator
from extractor.inference import Extractor  # ML package being evaluated
from shared.utils import setup_logging


class EvaluationResult(BaseModel):
    """Complete evaluation results."""

    total_samples: int
    metrics: dict
    predictions: list[dict]


class Evaluator:
    """Orchestrate evaluation process."""

    def __init__(self, config: EvalConfig):
        """Initialize evaluator.

        Args:
            config: Evaluation configuration
        """
        self.config = config
        setup_logging(config.log_level)

        # Initialize components
        self.ground_truth_loader = GroundTruthLoader(config.dataset)
        self.extractor = Extractor(endpoint=config.model.endpoint_name)
        self.metrics_calculator = MetricsCalculator(config.metrics)

        # Create output directory
        self.output_dir = Path(config.output.results_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def evaluate(self) -> EvaluationResult:
        """Run evaluation on dataset.

        Returns:
            Complete evaluation results
        """
        logger.info("Starting evaluation...")

        # Load ground truth data
        ground_truth_data = self.ground_truth_loader.load()
        logger.info(f"Loaded {len(ground_truth_data)} samples")

        # Limit samples if configured
        if self.config.evaluation.max_samples:
            ground_truth_data = ground_truth_data[: self.config.evaluation.max_samples]

        # Run inference on all samples
        predictions = []
        for item in tqdm(ground_truth_data, desc="Running inference"):
            try:
                prediction = self.extractor.extract(item.image_path)
                predictions.append(
                    {
                        "image_path": str(item.image_path),
                        "ground_truth": item.ground_truth.model_dump(),
                        "prediction": prediction.model_dump(),
                    }
                )
            except Exception as e:
                logger.error(f"Failed to process {item.image_path}: {e}")
                continue

        # Calculate metrics
        metrics = self.metrics_calculator.calculate(predictions)

        # Save results
        result = EvaluationResult(
            total_samples=len(predictions),
            metrics=metrics,
            predictions=predictions,
        )

        self._save_results(result)
        return result

    def _save_results(self, result: EvaluationResult) -> None:
        """Save evaluation results to disk."""
        import json

        # Save metrics
        metrics_path = self.output_dir / "metrics.json"
        with open(metrics_path, "w") as f:
            json.dump(result.metrics, f, indent=2)
        logger.info(f"Saved metrics to {metrics_path}")

        # Save predictions if configured
        if self.config.output.save_predictions:
            predictions_path = self.output_dir / "predictions.jsonl"
            with open(predictions_path, "w") as f:
                for pred in result.predictions:
                    f.write(json.dumps(pred) + "\n")
            logger.info(f"Saved predictions to {predictions_path}")
```

### ground_truth.py

```python
"""Ground truth data loading."""

import json
from pathlib import Path

from pydantic import BaseModel


class GroundTruthItem(BaseModel):
    """Single ground truth item."""

    image_path: Path
    ground_truth: dict


class GroundTruthLoader:
    """Load ground truth data from various sources."""

    def __init__(self, dataset_config: dict):
        """Initialize loader.

        Args:
            dataset_config: Dataset configuration
        """
        self.source = dataset_config["source"]
        self.ground_truth_file = dataset_config["ground_truth"]

    def load(self) -> list[GroundTruthItem]:
        """Load ground truth data.

        Returns:
            List of ground truth items

        Raises:
            FileNotFoundError: If ground truth file not found
        """
        # Handle S3 source
        if self.source.startswith("s3://"):
            return self._load_from_s3()

        # Handle local source
        return self._load_from_local()

    def _load_from_local(self) -> list[GroundTruthItem]:
        """Load from local file system."""
        source_path = Path(self.source)
        gt_path = source_path / self.ground_truth_file

        items = []
        with open(gt_path) as f:
            for line in f:
                data = json.loads(line)
                items.append(
                    GroundTruthItem(
                        image_path=source_path / data["image_path"],
                        ground_truth=data["ground_truth"],
                    )
                )
        return items

    def _load_from_s3(self) -> list[GroundTruthItem]:
        """Load from S3."""
        # Implementation for S3 loading
        pass
```

### metrics.py

```python
"""Metric calculations."""

from typing import Any


class MetricsCalculator:
    """Calculate evaluation metrics."""

    def __init__(self, metric_names: list[str]):
        """Initialize calculator.

        Args:
            metric_names: List of metrics to calculate
        """
        self.metric_names = metric_names

    def calculate(self, predictions: list[dict]) -> dict[str, Any]:
        """Calculate all configured metrics.

        Args:
            predictions: List of predictions with ground truth

        Returns:
            Dictionary of metric names to values
        """
        metrics = {}

        for metric_name in self.metric_names:
            if metric_name == "accuracy":
                metrics["accuracy"] = self._calculate_accuracy(predictions)
            elif metric_name == "precision":
                metrics["precision"] = self._calculate_precision(predictions)
            elif metric_name == "recall":
                metrics["recall"] = self._calculate_recall(predictions)
            elif metric_name == "f1_score":
                metrics["f1_score"] = self._calculate_f1(predictions)

        return metrics

    def _calculate_accuracy(self, predictions: list[dict]) -> float:
        """Calculate accuracy."""
        correct = sum(
            1
            for p in predictions
            if p["prediction"]["label"] == p["ground_truth"]["label"]
        )
        return correct / len(predictions) if predictions else 0.0

    def _calculate_precision(self, predictions: list[dict]) -> float:
        """Calculate precision."""
        # Implementation here
        pass

    def _calculate_recall(self, predictions: list[dict]) -> float:
        """Calculate recall."""
        # Implementation here
        pass

    def _calculate_f1(self, predictions: list[dict]) -> float:
        """Calculate F1 score."""
        precision = self._calculate_precision(predictions)
        recall = self._calculate_recall(predictions)
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)
```

### reporter.py and visualizer.py

```python
"""Report generation."""

from pathlib import Path


class ReportGenerator:
    """Generate evaluation reports."""

    def __init__(self, results_dir: Path):
        self.results_dir = results_dir

    def generate(self, format: str = "html") -> Path:
        """Generate report in specified format."""
        # Load results
        # Generate report
        # Save and return path
        pass
```

```python
"""Visualization generation."""

from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns


class Visualizer:
    """Generate evaluation visualizations."""

    def __init__(self, results_dir: Path):
        self.results_dir = results_dir
        self.plots_dir = results_dir / "plots"
        self.plots_dir.mkdir(exist_ok=True)

    def generate_all(self) -> None:
        """Generate all visualizations."""
        self.plot_confusion_matrix()
        self.plot_metrics_over_time()
        self.plot_error_distribution()

    def plot_confusion_matrix(self) -> None:
        """Generate confusion matrix plot."""
        # Implementation here
        pass
```

## Usage Examples

```bash
# Run evaluation with default config
cd packages/eval
uv run eval run

# Run with custom config and output directory
uv run eval run --config custom_config.yaml --output-dir results/experiment-1/

# Generate report from results
uv run eval report results/experiment-1/ --format html

# Generate visualizations
uv run eval visualize results/experiment-1/

# Verbose output
uv run eval run --verbose
```

## Best Practices

1. **Version Control Ground Truth**
   - Store ground truth data in version control or S3 with versioning
   - Track dataset versions in evaluation configs

2. **Reproducibility**
   - Set random seeds
   - Record model versions/endpoints
   - Save all configuration used

3. **Continuous Evaluation**
   - Run evaluations on every model change
   - Track metrics over time
   - Set up automated evaluation pipelines

4. **Comprehensive Metrics**
   - Include multiple metrics (accuracy, precision, recall, F1)
   - Generate confusion matrices
   - Analyze error patterns

5. **Clear Reporting**
   - Generate human-readable reports
   - Include visualizations
   - Document findings and recommendations

# CDK Patterns

## Infrastructure Package Structure

```
infra/
├── app.py                      # CDK app entry point
├── cdk.json                    # CDK configuration
├── pyproject.toml             # Package dependencies
├── src/infra/
│   ├── __init__.py
│   ├── cli.py                 # Click CLI entry point
│   ├── config.py              # Configuration loading
│   ├── constructs/            # Reusable constructs
│   │   ├── __init__.py
│   │   ├── api_gateway.py
│   │   ├── lambda_function.py
│   │   ├── sagemaker_endpoint.py
│   │   ├── ecs_service.py
│   │   └── ...
│   └── stacks/                # Stack definitions
│       ├── __init__.py
│       ├── ml_stack.py
│       ├── compute_stack.py
│       ├── data_stack.py
│       └── webapp_stack.py
└── tests/
    └── infra/
        ├── __init__.py
        └── test_stacks.py
```

## CDK App Entry Point

### app.py Pattern

```python
"""CDK application entry point."""

import os

import aws_cdk as cdk

from infra.config import load_infra_config
from infra.stacks.ml_stack import MLStack
from infra.stacks.compute_stack import ComputeStack
from infra.stacks.webapp_stack import WebAppStack


app = cdk.App()

# Get environment from context or environment variable
environment = app.node.try_get_context("environment") or os.getenv("ENVIRONMENT", "dev")

# Load configuration for environment
config = load_infra_config(environment)

# Define stacks with dependencies
ml_stack = MLStack(
    app,
    f"MLStack-{environment}",
    env=cdk.Environment(
        account=os.getenv("CDK_DEFAULT_ACCOUNT"),
        region=os.getenv("CDK_DEFAULT_REGION", "us-east-1"),
    ),
    config=config,
)

compute_stack = ComputeStack(
    app,
    f"ComputeStack-{environment}",
    env=cdk.Environment(
        account=os.getenv("CDK_DEFAULT_ACCOUNT"),
        region=os.getenv("CDK_DEFAULT_REGION", "us-east-1"),
    ),
    ml_endpoint=ml_stack.endpoint,  # Cross-stack reference
    config=config,
)

webapp_stack = WebAppStack(
    app,
    f"WebAppStack-{environment}",
    env=cdk.Environment(
        account=os.getenv("CDK_DEFAULT_ACCOUNT"),
        region=os.getenv("CDK_DEFAULT_REGION", "us-east-1"),
    ),
    api_endpoint=compute_stack.api_endpoint,  # Cross-stack reference
    config=config,
)

app.synth()
```

## Configuration Loading

### config.py Pattern

```python
"""Configuration loading for infrastructure."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class SageMakerEndpointConfig(BaseModel):
    """SageMaker endpoint configuration."""

    model_id: str
    instance_type: str
    min_instance_count: int = Field(ge=0)
    max_instance_count: int = Field(ge=1)
    scale_in_cooldown_seconds: int = Field(default=600, ge=0)
    scale_out_cooldown_seconds: int = Field(default=60, ge=0)
    volume_size_gb: int = Field(ge=1)
    endpoint_name: str | None = None


class ComputeConfig(BaseModel):
    """Compute resource configuration."""

    task_cpu: int = Field(default=256)
    task_memory: int = Field(default=512)
    desired_count: int = Field(default=1, ge=0)
    min_capacity: int = Field(default=1, ge=0)
    max_capacity: int = Field(default=10, ge=1)


class WebAppConfig(BaseModel):
    """Web application configuration."""

    domain_name: str | None = None
    certificate_arn: str | None = None


class InfraConfig(BaseModel):
    """Infrastructure configuration for an environment."""

    ml_endpoint: SageMakerEndpointConfig | None = None
    compute: ComputeConfig | None = None
    webapp: WebAppConfig | None = None


def load_infra_config(environment: str, config_dir: Path | None = None) -> InfraConfig:
    """Load infrastructure configuration for specified environment.

    Args:
        environment: Environment name (dev, staging, prod)
        config_dir: Path to config directory (defaults to repo root config/)

    Returns:
        Infrastructure configuration for the environment

    Raises:
        ValueError: If environment not found in config file
        FileNotFoundError: If config file doesn't exist
    """
    if config_dir is None:
        # Default to root config directory (infra is in packages/infra)
        config_dir = Path(__file__).parent.parent.parent.parent / "config"

    config_path = config_dir / "infra.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path) as f:
        all_configs = yaml.safe_load(f)

    env_config = all_configs.get(environment)
    if env_config is None:
        available = ", ".join(all_configs.keys())
        raise ValueError(
            f"Environment '{environment}' not found in {config_path}. "
            f"Available environments: {available}"
        )

    return InfraConfig(**env_config)
```

## Stack Patterns

### Basic Stack Pattern

```python
"""ML infrastructure stack."""

from aws_cdk import Stack
from aws_cdk import aws_iam as iam
from constructs import Construct

from infra.config import InfraConfig
from infra.constructs.sagemaker_endpoint import SageMakerEndpoint


class MLStack(Stack):
    """Stack for ML inference infrastructure."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        config: InfraConfig,
        **kwargs,
    ) -> None:
        """Initialize ML stack.

        Args:
            scope: CDK app or parent construct
            id: Stack ID
            config: Infrastructure configuration
            **kwargs: Additional stack arguments
        """
        super().__init__(scope, id, **kwargs)

        if config.ml_endpoint is None:
            return  # Skip if no ML endpoint configured

        # Create SageMaker execution role
        sagemaker_role = iam.Role(
            self,
            "sagemaker-execution-role",
            assumed_by=iam.ServicePrincipal("sagemaker.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AmazonSageMakerFullAccess"
                ),
            ],
        )

        # Create SageMaker endpoint using construct
        self.endpoint = SageMakerEndpoint(
            self,
            "ml-endpoint",
            config=config.ml_endpoint,
            execution_role=sagemaker_role,
        )
```

## Construct Patterns

### Reusable Construct Pattern

```python
"""SageMaker endpoint construct."""

from aws_cdk import aws_iam as iam
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_sagemaker as sagemaker
from constructs import Construct

from infra.config import SageMakerEndpointConfig


class SageMakerEndpoint(Construct):
    """Reusable construct for SageMaker endpoint with auto-scaling."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        config: SageMakerEndpointConfig,
        execution_role: iam.IRole,
    ) -> None:
        """Initialize SageMaker endpoint.

        Args:
            scope: Parent construct
            id: Construct ID
            config: Endpoint configuration
            execution_role: IAM role for SageMaker
        """
        super().__init__(scope, id)

        self.config = config
        self.execution_role = execution_role

        # Create S3 bucket for model artifacts
        self.model_bucket = s3.Bucket(
            self,
            "model-artifacts",
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
        )

        # Create SageMaker model
        self.model = sagemaker.CfnModel(
            self,
            "model",
            execution_role_arn=execution_role.role_arn,
            primary_container=sagemaker.CfnModel.ContainerDefinitionProperty(
                image=self._get_inference_image(),
                model_data_url=f"s3://{self.model_bucket.bucket_name}/model.tar.gz",
            ),
        )

        # Create endpoint configuration
        self.endpoint_config = sagemaker.CfnEndpointConfig(
            self,
            "endpoint-config",
            production_variants=[
                sagemaker.CfnEndpointConfig.ProductionVariantProperty(
                    model_name=self.model.attr_model_name,
                    variant_name="primary",
                    initial_instance_count=config.min_instance_count or 1,
                    instance_type=config.instance_type,
                    initial_variant_weight=1.0,
                )
            ],
        )

        # Create endpoint
        endpoint_name = config.endpoint_name or f"{id}-endpoint"
        self.endpoint = sagemaker.CfnEndpoint(
            self,
            "endpoint",
            endpoint_name=endpoint_name,
            endpoint_config_name=self.endpoint_config.attr_endpoint_config_name,
        )

        # Add auto-scaling if configured
        if config.min_instance_count == 0 or config.max_instance_count > 1:
            self._configure_auto_scaling()

    def _get_inference_image(self) -> str:
        """Get container image for inference."""
        # Return appropriate container image based on config
        # This is a simplified example
        return "763104351884.dkr.ecr.us-east-1.amazonaws.com/pytorch-inference:2.0.0-gpu-py310"

    def _configure_auto_scaling(self) -> None:
        """Configure auto-scaling for endpoint."""
        # Auto-scaling configuration here
        pass
```

## Common AWS Service Patterns

### Lambda Function Pattern

```python
"""Lambda function construct."""

from pathlib import Path

from aws_cdk import Duration
from aws_cdk import aws_iam as iam
from aws_cdk import aws_lambda as lambda_
from constructs import Construct


class DataProcessingFunction(Construct):
    """Lambda function for data processing."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        timeout: Duration = Duration.minutes(5),
        memory_size: int = 1024,
    ) -> None:
        super().__init__(scope, id)

        # Get path to Lambda code
        code_path = Path(__file__).parent.parent.parent / "lambda" / "data_processing"

        self.function = lambda_.Function(
            self,
            "function",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(str(code_path)),
            timeout=timeout,
            memory_size=memory_size,
            environment={
                "LOG_LEVEL": "INFO",
            },
        )
```

### ECS Service Pattern

```python
"""ECS service construct for FastAPI backend."""

from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_ecs as ecs
from aws_cdk import aws_ecs_patterns as ecs_patterns
from constructs import Construct


class FastAPIService(Construct):
    """ECS Fargate service for FastAPI backend."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        vpc: ec2.IVpc,
        task_cpu: int = 256,
        task_memory: int = 512,
    ) -> None:
        super().__init__(scope, id)

        # Create Fargate service with ALB
        self.service = ecs_patterns.ApplicationLoadBalancedFargateService(
            self,
            "service",
            vpc=vpc,
            cpu=task_cpu,
            memory_limit_mib=task_memory,
            desired_count=1,
            task_image_options=ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
                image=ecs.ContainerImage.from_asset("../packages/backend"),
                container_port=8000,
                environment={
                    "ENV": "production",
                },
            ),
            public_load_balancer=True,
        )

        # Configure health check
        self.service.target_group.configure_health_check(
            path="/health",
            interval=30,
        )

        self.load_balancer = self.service.load_balancer
        self.api_endpoint = self.load_balancer.load_balancer_dns_name
```

### S3 + CloudFront Pattern (Frontend)

```python
"""S3 + CloudFront for Next.js frontend."""

from aws_cdk import RemovalPolicy
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_cloudfront_origins as origins
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_s3_deployment as s3deploy
from constructs import Construct


class NextJSHosting(Construct):
    """S3 + CloudFront hosting for Next.js static export."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        domain_name: str | None = None,
    ) -> None:
        super().__init__(scope, id)

        # Create S3 bucket for static assets
        self.bucket = s3.Bucket(
            self,
            "frontend-bucket",
            public_read_access=False,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        # Create CloudFront distribution
        self.distribution = cloudfront.Distribution(
            self,
            "distribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(self.bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
            ),
            default_root_object="index.html",
            error_responses=[
                cloudfront.ErrorResponse(
                    http_status=404,
                    response_page_path="/404.html",
                    response_http_status=404,
                ),
            ],
        )

        # Deploy Next.js build to S3
        s3deploy.BucketDeployment(
            self,
            "deployment",
            sources=[s3deploy.Source.asset("../frontend/out")],
            destination_bucket=self.bucket,
            distribution=self.distribution,
            distribution_paths=["/*"],
        )

        self.url = f"https://{self.distribution.distribution_domain_name}"
```

### Bedrock Pattern (PREFERRED for LLMs)

**Use Bedrock for LLM inference instead of hosting models on SageMaker when possible.**

Benefits:
- No infrastructure management
- Pay-per-token pricing (no idle costs)
- Multiple foundation models (Claude, Titan, Llama, etc.)
- Built-in guardrails and safety features
- Faster deployment

```python
"""Bedrock access pattern for LLM inference."""

from aws_cdk import aws_iam as iam
from constructs import Construct


class BedrockAccess(Construct):
    """Grant Bedrock access to application resources."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        execution_role: iam.IRole,
        model_ids: list[str] | None = None,
    ) -> None:
        """Initialize Bedrock access.

        Args:
            scope: Parent construct
            id: Construct ID
            execution_role: IAM role to grant permissions to
            model_ids: Specific Bedrock model IDs to allow access to.
                      If None, allows access to all models.
                      Example: ["anthropic.claude-3-5-sonnet-20241022-v2:0"]
        """
        super().__init__(scope, id)

        self.execution_role = execution_role

        # Bedrock model access
        if model_ids:
            # Grant access to specific models
            for model_id in model_ids:
                execution_role.add_to_policy(
                    iam.PolicyStatement(
                        effect=iam.Effect.ALLOW,
                        actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                        resources=[
                            f"arn:aws:bedrock:*::foundation-model/{model_id}",
                        ],
                    )
                )
        else:
            # Grant access to all Bedrock models
            execution_role.add_to_policy(
                iam.PolicyStatement(
                    effect=iam.Effect.ALLOW,
                    actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                    resources=["arn:aws:bedrock:*::foundation-model/*"],
                )
            )


class BedrockLambdaFunction(Construct):
    """Lambda function with Bedrock access for LLM calls."""

    def __init__(
        self,
        scope: Construct,
        id: str,
        model_id: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0",
    ) -> None:
        """Initialize Lambda with Bedrock access.

        Args:
            scope: Parent construct
            id: Construct ID
            model_id: Bedrock model ID to use. Recommended models:
                - us.anthropic.claude-sonnet-4-5-20250929-v1:0 (balanced)
                - us.anthropic.claude-haiku-4-5-20251001-v1:0 (fast/cheap)
                - us.anthropic.claude-opus-4-5-20251101-v1:0 (most capable)
                - us.amazon.nova-2-lite-v1:0 (AWS native, cheap)
                - us.amazon.nova-pro-v1:0 (AWS native, balanced)
                - us.amazon.nova-premier-v1:0 (AWS native, premium)
        """
        super().__init__(scope, id)

        from pathlib import Path

        from aws_cdk import Duration
        from aws_cdk import aws_lambda as lambda_

        # Get path to Lambda code
        code_path = Path(__file__).parent.parent.parent / "lambda" / "bedrock_handler"

        self.function = lambda_.Function(
            self,
            "function",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=lambda_.Code.from_asset(str(code_path)),
            timeout=Duration.minutes(2),
            memory_size=512,
            environment={
                "BEDROCK_MODEL_ID": model_id,
                "AWS_REGION": "us-east-1",  # Bedrock region
            },
        )

        # Grant Bedrock access
        BedrockAccess(
            self,
            "bedrock-access",
            execution_role=self.function.role,
            model_ids=[model_id],
        )
```

#### Usage in Backend/Application

```python
"""Example: Using Bedrock with Strands Agents in application code."""

import boto3
from strands_agents import BedrockModel, Agent

# Initialize Bedrock client
bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")

# Create model using Strands Agents (PREFERRED)
# Recommended model IDs:
# - us.anthropic.claude-sonnet-4-5-20250929-v1:0 (balanced, default)
# - us.anthropic.claude-haiku-4-5-20251001-v1:0 (fast/cheap)
# - us.anthropic.claude-opus-4-5-20251101-v1:0 (most capable)
# - us.amazon.nova-2-lite-v1:0 (AWS native, cheapest)
# - us.amazon.nova-pro-v1:0 (AWS native, balanced)
# - us.amazon.nova-premier-v1:0 (AWS native, premium)
model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
    client=bedrock_runtime,
)

# Create agent
agent = Agent(
    model=model,
    system="You are a helpful assistant.",
)

# Use agent for LLM calls
response = agent.run("What is the capital of France?")
print(response.output)
```

#### When to Use Bedrock vs SageMaker

**Use Bedrock when:**
- Using foundation models (Claude, Llama, Titan, etc.)
- Want serverless, pay-per-use pricing
- Need quick deployment without infrastructure
- Using standard LLM inference

**Use SageMaker when:**
- Using custom fine-tuned models
- Need specific hardware (A100 GPUs, custom instances)
- Requiring dedicated throughput guarantees
- Using non-standard model frameworks

## CLI Entry Point

The infra package exposes a Click CLI via `[project.scripts]`. All CDK operations go through this CLI — never run `cdk` directly.

### cli.py Pattern

```python
"""Infrastructure CLI entry point."""

import subprocess
import sys
from pathlib import Path

import click


INFRA_DIR = Path(__file__).parent.parent.parent


@click.group()
def cli() -> None:
    """Infrastructure management CLI."""


@cli.command()
@click.argument("stack_name", required=False)
@click.option("--environment", "-e", default="dev", help="Target environment")
@click.option("--all", "deploy_all", is_flag=True, help="Deploy all stacks")
def deploy(stack_name: str | None, environment: str, deploy_all: bool) -> None:
    """Deploy infrastructure stacks."""
    cmd = ["cdk", "deploy", "--context", f"environment={environment}"]
    if deploy_all:
        cmd.append("--all")
    elif stack_name:
        cmd.append(stack_name)
    _run_cdk(cmd)


@cli.command()
@click.option("--environment", "-e", default="dev", help="Target environment")
def synth(environment: str) -> None:
    """Synthesize CloudFormation templates."""
    _run_cdk(["cdk", "synth", "--context", f"environment={environment}"])


@cli.command()
@click.argument("stack_name", required=False)
@click.option("--environment", "-e", default="dev", help="Target environment")
@click.option("--all", "destroy_all", is_flag=True, help="Destroy all stacks")
def destroy(stack_name: str | None, environment: str, destroy_all: bool) -> None:
    """Destroy infrastructure stacks."""
    cmd = ["cdk", "destroy", "--context", f"environment={environment}"]
    if destroy_all:
        cmd.append("--all")
    elif stack_name:
        cmd.append(stack_name)
    _run_cdk(cmd)


def _run_cdk(cmd: list[str]) -> None:
    """Run a CDK command from the infra package directory."""
    result = subprocess.run(cmd, cwd=INFRA_DIR)
    sys.exit(result.returncode)
```

## Deployment Commands

### Basic Deployment

```bash
# Deploy specific stack to dev
uv run infra deploy my-stack -e dev

# Deploy all stacks to prod
uv run infra deploy --all -e prod

# Synth (generate CloudFormation)
uv run infra synth -e dev

# Destroy stacks
uv run infra destroy --all -e dev
```

### Configuration Management

```yaml
# config/infra.yaml
dev:
  ml_endpoint:
    model_id: Qwen/Qwen3-VL-30B-A3B-Instruct
    instance_type: ml.g5.12xlarge
    min_instance_count: 0  # Scale to zero
    max_instance_count: 1
    scale_in_cooldown_seconds: 600
    scale_out_cooldown_seconds: 60
    volume_size_gb: 256

  compute:
    task_cpu: 256
    task_memory: 512
    desired_count: 1

prod:
  ml_endpoint:
    model_id: Qwen/Qwen3-VL-72B-Instruct
    instance_type: ml.p4d.24xlarge
    min_instance_count: 1  # Keep running
    max_instance_count: 3
    volume_size_gb: 512
    endpoint_name: qwen3-vl-prod-endpoint

  compute:
    task_cpu: 1024
    task_memory: 2048
    desired_count: 2
    min_capacity: 2
    max_capacity: 10
```

## Best Practices

1. **Separation of Concerns**
   - Use constructs for reusable components
   - Use stacks for deployment boundaries
   - Keep configuration in YAML files

2. **Environment Management**
   - Load environment from context or env vars
   - Use separate config sections per environment
   - Include environment in stack names

3. **Cross-Stack References**
   - Export outputs from one stack
   - Import as properties to dependent stacks
   - Manage deployment order with dependencies

4. **Security**
   - Use least-privilege IAM roles
   - Enable encryption by default
   - Block public access unless required

5. **Cost Optimization**
   - Use scale-to-zero for dev environments
   - Configure auto-scaling appropriately
   - Set removal policies for dev resources

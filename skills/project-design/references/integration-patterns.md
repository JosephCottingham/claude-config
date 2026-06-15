# Integration Patterns

## Component Communication

### Frontend <-> Backend

**Pattern:** HTTP REST API

```
frontend/ (Next.js)
    ↓ HTTP/HTTPS
backend package (FastAPI on ECS)
    ↓ boto3
SageMaker Endpoint / S3 / Other AWS Services
```

#### Frontend API Client

```typescript
// frontend/src/lib/api.ts
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export interface PredictionRequest {
  image_url: string
  model: string
}

export interface PredictionResponse {
  result: string
  confidence: number
  processing_time: number
}

export async function predict(request: PredictionRequest): Promise<PredictionResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/predict`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.statusText}`)
  }

  return response.json()
}
```

#### Backend API Endpoint

```python
"""FastAPI backend API."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.inference import InferenceClient

app = FastAPI(title="ML API", version="1.0.0")
inference_client = InferenceClient()


class PredictionRequest(BaseModel):
    """Prediction request schema."""

    image_url: str
    model: str


class PredictionResponse(BaseModel):
    """Prediction response schema."""

    result: str
    confidence: float
    processing_time: float


@app.post("/api/v1/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest) -> PredictionResponse:
    """Run inference on image."""
    try:
        result = await inference_client.predict(
            image_url=request.image_url,
            model=request.model,
        )
        return PredictionResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health() -> dict:
    """Health check endpoint."""
    return {"status": "healthy"}
```

### Backend <-> SageMaker

**Pattern:** boto3 SageMaker Runtime

```python
"""SageMaker inference client."""

import json

import boto3
from pydantic import BaseModel


class InferenceClient:
    """Client for SageMaker endpoint inference."""

    def __init__(self, endpoint_name: str):
        """Initialize inference client.

        Args:
            endpoint_name: SageMaker endpoint name
        """
        self.endpoint_name = endpoint_name
        self.client = boto3.client("sagemaker-runtime")

    async def predict(self, image_url: str, model: str) -> dict:
        """Run inference on image.

        Args:
            image_url: URL of image to process
            model: Model identifier

        Returns:
            Inference results
        """
        # Prepare input
        payload = {
            "image_url": image_url,
            "model": model,
        }

        # Invoke endpoint
        response = self.client.invoke_endpoint(
            EndpointName=self.endpoint_name,
            ContentType="application/json",
            Body=json.dumps(payload),
        )

        # Parse response
        result = json.loads(response["Body"].read().decode())
        return result
```

### Backend <-> Bedrock (PREFERRED for LLMs)

**Pattern:** Bedrock Runtime with Strands Agents

**Use Bedrock for LLM calls instead of self-hosted models when possible.**

```python
"""Bedrock client using Strands Agents (PREFERRED)."""

import boto3
from pydantic import BaseModel
from strands_agents import Agent, BedrockModel


class LLMRequest(BaseModel):
    """LLM request schema."""

    prompt: str
    system: str | None = None
    max_tokens: int = 1024


class LLMResponse(BaseModel):
    """LLM response schema."""

    output: str
    model_id: str
    input_tokens: int
    output_tokens: int


class BedrockClient:
    """Client for Bedrock LLM inference using Strands Agents."""

    def __init__(
        self,
        model_id: str = "us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        region: str = "us-east-1",
    ):
        """Initialize Bedrock client.

        Args:
            model_id: Bedrock model ID. Recommended:
                - us.anthropic.claude-sonnet-4-5-20250929-v1:0 (balanced, default)
                - us.anthropic.claude-haiku-4-5-20251001-v1:0 (fast/cheap)
                - us.anthropic.claude-opus-4-5-20251101-v1:0 (most capable)
                - us.amazon.nova-2-lite-v1:0 (AWS native, cheapest)
                - us.amazon.nova-pro-v1:0 (AWS native, balanced)
                - us.amazon.nova-premier-v1:0 (AWS native, premium)
            region: AWS region for Bedrock
        """
        self.model_id = model_id
        self.bedrock_runtime = boto3.client("bedrock-runtime", region_name=region)

        # Create model using Strands Agents
        self.model = BedrockModel(
            model_id=model_id,
            client=self.bedrock_runtime,
        )

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate LLM response.

        Args:
            request: LLM request with prompt and settings

        Returns:
            LLM response with output and token usage
        """
        # Create agent with system prompt
        agent = Agent(
            model=self.model,
            system=request.system or "You are a helpful assistant.",
        )

        # Run inference
        response = agent.run(
            request.prompt,
            max_tokens=request.max_tokens,
        )

        # Return structured response
        return LLMResponse(
            output=response.output,
            model_id=self.model_id,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
        )


# Usage in FastAPI
from fastapi import FastAPI, HTTPException

app = FastAPI()
bedrock_client = BedrockClient()


@app.post("/api/v1/generate", response_model=LLMResponse)
async def generate(request: LLMRequest) -> LLMResponse:
    """Generate LLM response using Bedrock."""
    try:
        return await bedrock_client.generate(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### LLM Orchestration with Strands Agents

**Pattern:** Strands Agents for complex LLM workflows

Strands Agents provides:
- Tool/function calling
- Multi-step reasoning
- State management
- Structured outputs
- Memory and context handling

```python
"""Advanced LLM orchestration with tools using Strands Agents."""

import boto3
from pydantic import BaseModel, Field
from strands_agents import Agent, BedrockModel, Tool


# Define tools with Pydantic models
class WeatherQuery(BaseModel):
    """Weather query parameters."""

    location: str = Field(description="City name or location")
    units: str = Field(default="celsius", description="Temperature units")


class WeatherResult(BaseModel):
    """Weather query result."""

    location: str
    temperature: float
    conditions: str


def get_weather(query: WeatherQuery) -> WeatherResult:
    """Get weather for a location.

    Args:
        query: Weather query parameters

    Returns:
        Current weather information
    """
    # In real implementation, call weather API
    return WeatherResult(
        location=query.location,
        temperature=22.5,
        conditions="Sunny",
    )


# Create tool from function
weather_tool = Tool.from_function(get_weather)


class DataQuery(BaseModel):
    """Database query parameters."""

    query: str = Field(description="SQL query to execute")


class DataResult(BaseModel):
    """Database query result."""

    rows: list[dict]
    count: int


def query_database(query: DataQuery) -> DataResult:
    """Query application database.

    Args:
        query: SQL query parameters

    Returns:
        Query results
    """
    # In real implementation, execute query
    return DataResult(rows=[], count=0)


# Create tool from function
database_tool = Tool.from_function(query_database)


class AgentOrchestrator:
    """Orchestrate LLM with tools for complex tasks."""

    def __init__(self):
        """Initialize agent with Bedrock and tools."""
        bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")

        # Use recommended Bedrock model
        model = BedrockModel(
            model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            client=bedrock_runtime,
        )

        # Create agent with tools
        self.agent = Agent(
            model=model,
            system="You are a helpful assistant with access to weather and database tools.",
            tools=[weather_tool, database_tool],
        )

    async def process_query(self, user_query: str) -> str:
        """Process user query with tool usage.

        Args:
            user_query: Natural language query from user

        Returns:
            Agent response after using appropriate tools
        """
        # Agent automatically decides which tools to use
        response = self.agent.run(user_query)
        return response.output


# Usage in FastAPI
app = FastAPI()
orchestrator = AgentOrchestrator()


@app.post("/api/v1/query")
async def query(request: dict) -> dict:
    """Process natural language query with tool orchestration."""
    result = await orchestrator.process_query(request["query"])
    return {"response": result}
```

### Multi-Agent Patterns with Strands Agents

```python
"""Multi-agent collaboration pattern."""

from strands_agents import Agent, BedrockModel
from strands_agents.patterns import A2A


class ResearchPipeline:
    """Multi-agent research pipeline."""

    def __init__(self):
        """Initialize research and writing agents."""
        bedrock_runtime = boto3.client("bedrock-runtime", region_name="us-east-1")

        # Use recommended Bedrock model
        model = BedrockModel(
            model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            client=bedrock_runtime,
        )

        # Research agent
        self.researcher = Agent(
            model=model,
            system="You are a research assistant. Gather and analyze information.",
        )

        # Writing agent
        self.writer = Agent(
            model=model,
            system="You are a technical writer. Create clear, well-structured content.",
        )

    async def generate_report(self, topic: str) -> str:
        """Generate research report using multiple agents.

        Args:
            topic: Research topic

        Returns:
            Completed research report
        """
        # Agent-to-Agent (A2A) pattern
        # Researcher gathers information
        research = self.researcher.run(f"Research the topic: {topic}")

        # Writer creates report based on research
        report = self.writer.run(
            f"Write a comprehensive report based on this research:\n\n{research.output}"
        )

        return report.output
```

### When to Use Each Pattern

**Use Bedrock + Strands Agents when:**
- Needing LLM capabilities (text generation, analysis, extraction)
- Using foundation models (Claude, Llama, etc.)
- Requiring tool/function calling
- Building conversational interfaces
- Multi-agent orchestration

**Use SageMaker when:**
- Custom fine-tuned models
- Computer vision models
- Non-LLM ML inference
- Specific hardware requirements

### Data Processing <-> S3

**Pattern:** boto3 S3 for data storage

```python
"""S3 data operations."""

from pathlib import Path

import boto3
from botocore.exceptions import ClientError


class S3DataStore:
    """S3 data storage operations."""

    def __init__(self, bucket_name: str):
        """Initialize S3 data store.

        Args:
            bucket_name: S3 bucket name
        """
        self.bucket_name = bucket_name
        self.s3_client = boto3.client("s3")

    def upload_file(self, local_path: Path, s3_key: str) -> str:
        """Upload file to S3.

        Args:
            local_path: Local file path
            s3_key: S3 object key

        Returns:
            S3 URI of uploaded file
        """
        self.s3_client.upload_file(str(local_path), self.bucket_name, s3_key)
        return f"s3://{self.bucket_name}/{s3_key}"

    def download_file(self, s3_key: str, local_path: Path) -> None:
        """Download file from S3.

        Args:
            s3_key: S3 object key
            local_path: Local destination path
        """
        local_path.parent.mkdir(parents=True, exist_ok=True)
        self.s3_client.download_file(self.bucket_name, s3_key, str(local_path))

    def list_objects(self, prefix: str) -> list[str]:
        """List objects with prefix.

        Args:
            prefix: S3 key prefix

        Returns:
            List of S3 keys
        """
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name, Prefix=prefix)
        return [obj["Key"] for obj in response.get("Contents", [])]
```

### Evaluation <-> ML Package

**Pattern:** Direct Python imports with workspace dependencies

```python
"""Evaluation using ML package."""

from pathlib import Path

from pydantic import BaseModel

from extractor.inference import Extractor  # Workspace dependency
from shared.utils import load_image  # Workspace dependency


class EvaluationResult(BaseModel):
    """Evaluation result for single example."""

    image_path: str
    ground_truth: dict
    prediction: dict
    metrics: dict


class Evaluator:
    """Evaluate ML model performance."""

    def __init__(self, model_endpoint: str):
        """Initialize evaluator.

        Args:
            model_endpoint: SageMaker endpoint name or local model path
        """
        self.extractor = Extractor(endpoint=model_endpoint)

    def evaluate_single(
        self, image_path: Path, ground_truth: dict
    ) -> EvaluationResult:
        """Evaluate single example.

        Args:
            image_path: Path to input image
            ground_truth: Ground truth annotations

        Returns:
            Evaluation result with metrics
        """
        # Load image
        image = load_image(image_path)

        # Run inference
        prediction = self.extractor.extract(image)

        # Calculate metrics
        metrics = self._calculate_metrics(prediction, ground_truth)

        return EvaluationResult(
            image_path=str(image_path),
            ground_truth=ground_truth,
            prediction=prediction.model_dump(),
            metrics=metrics,
        )

    def _calculate_metrics(self, prediction: dict, ground_truth: dict) -> dict:
        """Calculate metrics comparing prediction to ground truth."""
        # Metric calculation logic
        pass
```

### Batch Processing <-> AWS Batch / Lambda

**Pattern:** Event-driven processing

#### Lambda Triggered by S3

```python
"""Lambda function for S3 event processing."""

import json
import os

import boto3


def handler(event, context):
    """Process S3 upload events.

    Args:
        event: S3 event notification
        context: Lambda context
    """
    s3_client = boto3.client("s3")
    sqs_client = boto3.client("sqs")
    queue_url = os.environ["PROCESSING_QUEUE_URL"]

    for record in event["Records"]:
        # Get S3 object info
        bucket = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]

        # Send to processing queue
        message = {
            "bucket": bucket,
            "key": key,
            "timestamp": record["eventTime"],
        }

        sqs_client.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps(message),
        )

    return {"statusCode": 200, "body": "Processed"}
```

#### SQS Worker Pattern

```python
"""SQS worker for batch processing."""

import json

import boto3


class SQSWorker:
    """Process messages from SQS queue."""

    def __init__(self, queue_url: str):
        """Initialize SQS worker.

        Args:
            queue_url: SQS queue URL
        """
        self.queue_url = queue_url
        self.sqs_client = boto3.client("sqs")

    def process_messages(self, max_messages: int = 10) -> None:
        """Poll and process messages from queue.

        Args:
            max_messages: Maximum messages to receive
        """
        while True:
            # Receive messages
            response = self.sqs_client.receive_message(
                QueueUrl=self.queue_url,
                MaxNumberOfMessages=max_messages,
                WaitTimeSeconds=20,  # Long polling
            )

            messages = response.get("Messages", [])
            if not messages:
                continue

            for message in messages:
                try:
                    # Process message
                    body = json.loads(message["Body"])
                    self._process_item(body)

                    # Delete message after successful processing
                    self.sqs_client.delete_message(
                        QueueUrl=self.queue_url,
                        ReceiptHandle=message["ReceiptHandle"],
                    )
                except Exception as e:
                    print(f"Error processing message: {e}")
                    # Message will become visible again after visibility timeout

    def _process_item(self, item: dict) -> None:
        """Process single item from queue."""
        # Processing logic here
        pass
```

## Data Flow Patterns

### ML Training Pipeline

```
data-util package
    ↓ Downloads/preprocesses data
S3 (raw-data/)
    ↓ Transforms/augments
S3 (processed-data/)
    ↓ Trains model
S3 (model-artifacts/)
    ↓ Deploys
SageMaker Endpoint
```

### Evaluation Pipeline

```
data-util package
    ↓ Creates evaluation dataset
S3 (evaluation-data/)
    ↓ Loads data + runs inference
eval package
    ↓ Generates metrics/reports
S3 (evaluation-results/)
```

### Real-time Inference Flow

```
User Browser
    ↓ HTTP Request
Next.js Frontend
    ↓ API Call
FastAPI Backend (ECS)
    ↓ invoke_endpoint()
SageMaker Endpoint
    ↓ Response
FastAPI Backend
    ↓ JSON Response
Next.js Frontend
    ↓ Rendered UI
User Browser
```

### Batch Processing Flow

```
Data Upload
    ↓ S3 PutObject event
Lambda Trigger
    ↓ Sends message
SQS Queue
    ↓ Polls messages
ECS Task / Batch Job
    ↓ Processes batch
S3 (results/)
    ↓ Notification
SNS / EventBridge
```

## Configuration Sharing

### Shared Configuration Pattern

```python
"""Shared configuration across packages."""

from pathlib import Path

import yaml
from pydantic import BaseModel


class AWSConfig(BaseModel):
    """AWS resource configuration."""

    region: str
    endpoint_name: str
    bucket_name: str


class SharedConfig(BaseModel):
    """Shared configuration across packages."""

    aws: AWSConfig
    log_level: str = "INFO"

    @classmethod
    def from_yaml(cls, path: Path) -> "SharedConfig":
        """Load from YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)


# Load from root config directory
def load_shared_config(environment: str = "dev") -> SharedConfig:
    """Load shared configuration for environment."""
    config_dir = Path(__file__).parent.parent / "config"
    config_path = config_dir / f"{environment}.yaml"
    return SharedConfig.from_yaml(config_path)
```

### Environment Variables

```bash
# .env.local (frontend)
NEXT_PUBLIC_API_URL=http://localhost:8000

# .env (backend)
AWS_REGION=us-east-1
SAGEMAKER_ENDPOINT_NAME=qwen3-vl-dev-endpoint
S3_BUCKET_NAME=ml-data-dev
LOG_LEVEL=INFO
```

## Authentication & Authorization

### API Key Pattern (Simple)

```python
"""API key authentication for FastAPI."""

from fastapi import Header, HTTPException, Security
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-api-key"
api_key_header = APIKeyHeader(name="X-API-Key")


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """Verify API key."""
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key


@app.get("/api/v1/protected")
async def protected_endpoint(api_key: str = Security(verify_api_key)):
    """Protected endpoint requiring API key."""
    return {"message": "Access granted"}
```

### IAM Roles (AWS Services)

```python
"""Use IAM roles for AWS service communication."""

import boto3

# When running in ECS/Lambda, boto3 automatically uses task/execution role
# No credentials needed in code
s3_client = boto3.client("s3")
sagemaker_runtime = boto3.client("sagemaker-runtime")

# IAM policies are defined in CDK infrastructure
```

## Error Handling & Retries

### Exponential Backoff Pattern

```python
"""Retry with exponential backoff."""

import time
from typing import Any, Callable


def retry_with_backoff(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> Any:
    """Retry function with exponential backoff.

    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds

    Returns:
        Function result

    Raises:
        Last exception if all retries fail
    """
    for attempt in range(max_retries + 1):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries:
                raise

            delay = min(base_delay * (2 ** attempt), max_delay)
            print(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
            time.sleep(delay)
```

## Monitoring & Logging

### Structured Logging Pattern

```python
"""Structured logging with context."""

from loguru import logger


# Configure logger
logger.add(
    "logs/app.log",
    rotation="500 MB",
    retention="10 days",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    serialize=True,  # JSON output
)


# Log with context
logger.info(
    "Processing request",
    request_id="abc123",
    user_id="user456",
    endpoint="/api/v1/predict",
)
```

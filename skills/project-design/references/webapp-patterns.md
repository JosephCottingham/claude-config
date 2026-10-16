# Web Application Patterns

## Directory Structure

```
root/
├── frontend/                   # Next.js frontend (NOT in packages/)
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   ├── components/        # React components
│   │   │   └── ui/           # shadcn/ui components
│   │   └── lib/              # Utilities and API clients
│   ├── public/               # Static assets
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   ├── components.json       # shadcn/ui config
│   └── tsconfig.json
└── packages/
    └── backend/              # FastAPI backend package
        ├── pyproject.toml
        ├── Dockerfile
        └── src/backend/
            ├── __init__.py
            ├── main.py       # FastAPI app
            ├── api/          # API routes
            ├── models/       # Pydantic models
            └── services/     # Business logic
```

## Frontend Setup (Next.js + Tailwind + shadcn/ui)

### Initial Setup Commands

```bash
# Create Next.js app with TypeScript
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir

cd frontend

# Install shadcn/ui
npx shadcn@latest init

# Install additional dependencies
npm install @tanstack/react-query axios date-fns
```

### Next.js Configuration

```typescript
// frontend/next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'export',  // For static export to S3/CloudFront
  images: {
    unoptimized: true,  // Required for static export
  },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}

module.exports = nextConfig
```

### Tailwind Configuration

```typescript
// frontend/tailwind.config.ts
import type { Config } from 'tailwindcss'

const config: Config = {
  darkMode: ['class'],
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))',
        },
        // ... more shadcn/ui colors
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
}

export default config
```

### API Client Setup

```typescript
// frontend/src/lib/api.ts
import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

// Types
export interface PredictionRequest {
  image_url: string
  model: string
}

export interface PredictionResponse {
  result: string
  confidence: number
  processing_time: number
}

// API functions
export const predictionApi = {
  predict: async (request: PredictionRequest): Promise<PredictionResponse> => {
    const response = await apiClient.post<PredictionResponse>(
      '/api/v1/predict',
      request
    )
    return response.data
  },
}

export const healthApi = {
  check: async (): Promise<{ status: string }> => {
    const response = await apiClient.get('/health')
    return response.data
  },
}
```

### React Query Setup

```typescript
// frontend/src/app/providers.tsx
'use client'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1 minute
            refetchOnWindowFocus: false,
          },
        },
      })
  )

  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  )
}
```

### Page Example with shadcn/ui

```typescript
// frontend/src/app/page.tsx
'use client'

import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { predictionApi, type PredictionRequest } from '@/lib/api'

export default function Home() {
  const [imageUrl, setImageUrl] = useState('')

  const predictMutation = useMutation({
    mutationFn: (request: PredictionRequest) => predictionApi.predict(request),
    onSuccess: (data) => {
      console.log('Prediction result:', data)
    },
    onError: (error) => {
      console.error('Prediction failed:', error)
    },
  })

  const handlePredict = () => {
    if (!imageUrl) return
    predictMutation.mutate({
      image_url: imageUrl,
      model: 'default',
    })
  }

  return (
    <div className="container mx-auto p-8">
      <Card>
        <CardHeader>
          <CardTitle>ML Inference</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Input
            type="text"
            placeholder="Image URL"
            value={imageUrl}
            onChange={(e) => setImageUrl(e.target.value)}
          />
          <Button
            onClick={handlePredict}
            disabled={predictMutation.isPending}
          >
            {predictMutation.isPending ? 'Processing...' : 'Predict'}
          </Button>

          {predictMutation.isSuccess && (
            <div className="mt-4 p-4 border rounded">
              <p className="font-semibold">Result:</p>
              <pre className="mt-2 text-sm">
                {JSON.stringify(predictMutation.data, null, 2)}
              </pre>
            </div>
          )}

          {predictMutation.isError && (
            <div className="mt-4 p-4 border border-red-500 rounded text-red-500">
              Error: {(predictMutation.error as Error).message}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
```

### Common shadcn/ui Components

```bash
# Install commonly used components
npx shadcn@latest add button
npx shadcn@latest add card
npx shadcn@latest add input
npx shadcn@latest add label
npx shadcn@latest add select
npx shadcn@latest add table
npx shadcn@latest add dialog
npx shadcn@latest add toast
npx shadcn@latest add form
npx shadcn@latest add dropdown-menu
```

### Per-project UI setup

The shared config gives Claude the `shadcn` and `b2b-ui` skills and the `ui-reviewer` agent. Set up these items in each app repo:

- **Primitive layer:** set the primitive library (Radix or Base UI) in `components.json`, so `init` and `add` do not mix the two.
- **Theme tokens:** set the colors, radius and fonts once (for example with tweakcn), then commit them. Add success and warning tokens if the app needs them.
- **Private registry:** put shared app components (cards, alerts, table cells) in a private shadcn registry. List it under `registries` in each app's `components.json`.
- **Formatting:** keep one `format.ts` helper for currency, percent and dates, built on `Intl`.
- **Tables:** use TanStack Table with the shadcn `Table`. Copy the tablecn patterns for filters, URL state and the selection action bar.
- **Charts:** `npx shadcn@latest add chart` (Recharts).
- **Lint:** `eslint-plugin-better-tailwindcss` to reject arbitrary values and classes outside the theme.
- **Accessibility in CI:** `@axe-core/playwright` on the main pages.

In a monorepo, run shadcn commands with `-c packages/<app>`.

## Backend Setup (FastAPI)

### Package Structure

```
packages/backend/
├── pyproject.toml
├── Dockerfile
├── README.md
├── src/backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration
│   ├── api/                 # API routes
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── predict.py
│   │   │   └── health.py
│   ├── models/              # Pydantic models
│   │   ├── __init__.py
│   │   ├── request.py
│   │   └── response.py
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   └── inference.py
│   └── utils/
│       ├── __init__.py
│       └── logging.py
└── tests/
    └── backend/
```

### pyproject.toml

```toml
[project]
name = "backend"
version = "0.1.0"
description = "FastAPI backend service"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "boto3>=1.34.0",
    "python-multipart>=0.0.6",  # For file uploads
    "loguru>=0.7.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### FastAPI Application

```python
"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.v1 import predict, health
from backend.config import settings

app = FastAPI(
    title="ML Backend API",
    description="Backend API for ML inference",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["health"])
app.include_router(predict.router, prefix="/api/v1", tags=["prediction"])


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    # Initialize connections, load models, etc.
    pass


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    # Close connections, cleanup resources
    pass
```

### Configuration

```python
"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # API settings
    api_title: str = "ML Backend API"
    api_version: str = "1.0.0"
    cors_origins: list[str] = ["http://localhost:3000"]

    # AWS settings
    aws_region: str = "us-east-1"
    sagemaker_endpoint_name: str
    s3_bucket_name: str

    # Logging
    log_level: str = "INFO"


settings = Settings()
```

### API Routes

```python
"""Prediction API routes."""

from fastapi import APIRouter, HTTPException
from loguru import logger

from backend.models.request import PredictionRequest
from backend.models.response import PredictionResponse
from backend.services.inference import InferenceService

router = APIRouter()
inference_service = InferenceService()


@router.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest) -> PredictionResponse:
    """Run inference on image.

    Args:
        request: Prediction request with image URL and model

    Returns:
        Prediction results with confidence and timing

    Raises:
        HTTPException: If inference fails
    """
    try:
        logger.info(f"Prediction request: {request.image_url}")
        result = await inference_service.predict(
            image_url=request.image_url,
            model=request.model,
        )
        return PredictionResponse(**result)
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

```python
"""Health check routes."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy", "service": "backend"}


@router.get("/ready")
async def readiness_check() -> dict:
    """Readiness check endpoint."""
    # Check dependencies (database, SageMaker, etc.)
    return {"status": "ready"}
```

### Pydantic Models

```python
"""Request models."""

from pydantic import BaseModel, Field, HttpUrl


class PredictionRequest(BaseModel):
    """Prediction request schema."""

    image_url: HttpUrl = Field(..., description="URL of image to process")
    model: str = Field("default", description="Model identifier")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "image_url": "https://example.com/image.jpg",
                    "model": "default",
                }
            ]
        }
    }
```

```python
"""Response models."""

from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    """Prediction response schema."""

    result: str = Field(..., description="Prediction result")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score")
    processing_time: float = Field(..., gt=0, description="Processing time in seconds")
```

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy package files
COPY pyproject.toml ./
COPY src/ ./src/

# Install dependencies
RUN uv pip install --system -e .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Running Locally

```bash
# Development mode
cd packages/backend
uv run uvicorn backend.main:app --reload --port 8000

# Production mode
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Development Workflow

### Local Development Setup

1. **Start Backend:**
```bash
cd packages/backend
uv run uvicorn backend.main:app --reload --port 8000
```

2. **Start Frontend:**
```bash
cd frontend
npm run dev
```

3. **Access:**
   - Frontend: http://localhost:3000
   - Backend API docs: http://localhost:8000/docs

### Environment Variables

```bash
# frontend/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000

# packages/backend/.env
AWS_REGION=us-east-1
SAGEMAKER_ENDPOINT_NAME=qwen3-vl-dev-endpoint
S3_BUCKET_NAME=ml-data-dev
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:3000"]
```

### Building for Production

```bash
# Frontend (static export)
cd frontend
npm run build
# Output in: frontend/out/

# Backend (Docker image)
cd packages/backend
docker build -t backend:latest .
```

## Deployment

### Frontend to S3 + CloudFront

```bash
# Build static export
cd frontend
npm run build

# Deploy via CDK (handled in infra package)
cd ../packages/infra
uv run cdk deploy WebAppStack --context environment=prod
```

### Backend to ECS Fargate

```bash
# Build and push Docker image
cd packages/backend
docker build -t backend:latest .
docker tag backend:latest <account>.dkr.ecr.<region>.amazonaws.com/backend:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/backend:latest

# Deploy via CDK
cd ../infra
uv run cdk deploy ComputeStack --context environment=prod
```

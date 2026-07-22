"""Lambda entry point for CloudCompress.

This module wraps the FastAPI application with Mangum, which translates
AWS Lambda + API Gateway events into ASGI-compatible requests and back.

Lambda configuration (template.yaml):
    Handler: backend.lambda_handler.handler
    Runtime: python3.12

The same handler works with:
- Floci  (local emulation on http://localhost:4566)
- Real AWS Lambda + API Gateway HTTP API / REST API
"""

from __future__ import annotations

from mangum import Mangum

from backend.api import app

# lifespan="off" avoids startup/shutdown lifecycle issues in Lambda's
# stateless, ephemeral execution environment.
handler = Mangum(app, lifespan="off")

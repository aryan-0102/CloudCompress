"""FastAPI REST service for CloudCompress.

Run with:
    uvicorn backend.api:app --reload                  # from project root
    uvicorn api:app --reload --app-dir backend        # from backend/ dir

Environment variables
---------------------
CLOUDCOMPRESS_MAX_BYTES : int
    Maximum accepted upload size in bytes (default 209715200 = 200 MB).
CLOUDCOMPRESS_ALLOW_ORIGINS : str
    Comma-separated list of allowed CORS origins (default "*").
"""

from __future__ import annotations

import base64
import os
from io import BytesIO

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.compression import SUPPORTED_TYPES, compress_uploaded_file

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

_MAX_BYTES: int = int(os.getenv("CLOUDCOMPRESS_MAX_BYTES", str(200 * 1024 * 1024)))
_ALLOW_ORIGINS: list[str] = [
    o.strip()
    for o in os.getenv("CLOUDCOMPRESS_ALLOW_ORIGINS", "*").split(",")
    if o.strip()
]

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="CloudCompress API",
    description="File compression service for PDF, PNG, JPG, and TXT files.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOW_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class HealthResponse(BaseModel):
    status: str


class CompressResponse(BaseModel):
    filename: str
    mime_type: str
    file_type: str
    original_size: int
    compressed_size: int
    reduction_percent: float
    data: str  # base64-encoded compressed bytes


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/health", response_model=HealthResponse, summary="Health check")
def health() -> HealthResponse:
    """Return a simple liveness signal."""
    return HealthResponse(status="ok")


@app.get(
    "/supported-types",
    summary="List supported file extensions",
)
def supported_types() -> dict[str, list[str]]:
    """Return the file extensions accepted by the /compress endpoint."""
    return {"types": list(SUPPORTED_TYPES)}


@app.post("/compress", response_model=CompressResponse, summary="Compress a file")
async def compress(
    file: UploadFile = File(..., description="File to compress (PDF, PNG, JPG, TXT)"),
    compression_level: int = Form(
        5,
        ge=1,
        le=9,
        description="Compression aggressiveness: 1 (lowest) – 9 (highest).",
    ),
) -> CompressResponse:
    """Compress an uploaded file and return the result as base64-encoded JSON.

    The caller is responsible for decoding the ``data`` field from base64 to obtain
    the raw compressed bytes for storage or download.
    """
    extension = (file.filename or "").rsplit(".", 1)[-1].lower()
    if extension not in SUPPORTED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported file type '.{extension}'. "
                f"Accepted: {', '.join(SUPPORTED_TYPES)}."
            ),
        )

    raw = await file.read()
    original_size = len(raw)

    if original_size > _MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=(
                f"File too large ({original_size / 1024 / 1024:.2f} MB). "
                f"Maximum allowed is {_MAX_BYTES / 1024 / 1024:.0f} MB."
            ),
        )

    # Wrap bytes in a file-like object so compression.py can seek/read it.
    file_obj = BytesIO(raw)
    file_obj.name = file.filename or f"upload.{extension}"

    output = compress_uploaded_file(file_obj, compression_level)

    compressed_size = len(output.data)
    reduction_percent = (
        max(0.0, round((1 - compressed_size / original_size) * 100, 2))
        if original_size
        else 0.0
    )

    return CompressResponse(
        filename=output.filename,
        mime_type=output.mime_type,
        file_type=output.file_type,
        original_size=original_size,
        compressed_size=compressed_size,
        reduction_percent=reduction_percent,
        data=base64.b64encode(output.data).decode("ascii"),
    )

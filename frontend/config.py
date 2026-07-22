"""Frontend configuration – reads runtime settings from environment variables.

Usage
-----
    from frontend.config import BACKEND_URL

    url = f"{BACKEND_URL}/compress"

Environment variables
---------------------
BACKEND_URL : str
    Base URL of the CloudCompress API server.
    Default: "http://localhost:8000"
    Example: "http://api.example.com:8000"
"""

from __future__ import annotations

import os

BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
"""Base URL for the CloudCompress backend API (no trailing slash)."""

# app/security.py
from __future__ import annotations
import os
from fastapi import Header, HTTPException, status

API_KEY_ENV = "API_KEY"

def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = os.getenv(API_KEY_ENV)
    if expected is None:
        # No key configured → block writes so you don't accidentally expose mutating endpoints
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Server is not configured with an API key. Set environment variable API_KEY.",
        )
    if not x_api_key or x_api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )

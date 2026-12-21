"""
SecureFlow - Minimal FastAPI Application (clean demo)
=====================================================

This is the clean application used by CI/staging demos.
Intentionally vulnerable examples live in demo/fixtures/.
"""

from fastapi import FastAPI

app = FastAPI(title="SecureFlow Demo App", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"message": "SecureFlow demo app running"}

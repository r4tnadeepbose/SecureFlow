"""
SecureFlow - Lab FastAPI Application
====================================

WARNING: This application intentionally contains vulnerable code patterns
for demonstrating the DevSecOps security pipeline (Semgrep SAST targets,
Gitleaks targets, ZAP DAST targets). NEVER deploy to production.
"""

import os
import sqlite3
import pickle
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="SecureFlow Lab App", version="1.0.0")

# ---------------------------------------------------------------------------
# INTENTIONAL VULNERABILITY: Hardcoded secrets (Gitleaks / Semgrep targets)
# ---------------------------------------------------------------------------
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"          # nosec - lab demo
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"  # nosec
DATABASE_PASSWORD = "P@ssw0rd123"                      # nosec - lab demo
STRIPE_API_KEY = "sk_test_51ExampleStripeSecretKeyDoNotCommit"  # nosec


# ---------------------------------------------------------------------------
# INTENTIONAL VULNERABILITY: SQL injection via string concatenation (Semgrep)
# ---------------------------------------------------------------------------
def get_user_by_username(username: str):
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE username = '" + username + "'"  # nosec
    cursor.execute(query)
    return cursor.fetchall()


# ---------------------------------------------------------------------------
# INTENTIONAL VULNERABILITY: Reflected XSS (Semgrep / ZAP target)
# ---------------------------------------------------------------------------
@app.get("/greet", response_class=HTMLResponse)
async def greet(name: Optional[str] = Query(None)):
    if name:
        return f"<h1>Hello, {name}!</h1>"  # nosec - reflected XSS
    return "<h1>Hello, Guest!</h1>"


# ---------------------------------------------------------------------------
# INTENTIONAL VULNERABILITY: Insecure deserialisation (Semgrep target)
# ---------------------------------------------------------------------------
def load_user_profile(data: bytes):
    return pickle.loads(data)  # nosec - lab demo


# ---------------------------------------------------------------------------
# Safe endpoints for DAST to exercise
# ---------------------------------------------------------------------------
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/items/{item_id}")
async def read_item(item_id: int, q: Optional[str] = None):
    return {"item_id": item_id, "q": q}


@app.post("/login")
async def login():
    return JSONResponse({"message": "login endpoint (lab only)"})


@app.get("/")
async def root():
    return {
        "app": "SecureFlow Lab",
        "endpoints": ["/health", "/greet?name=", "/items/{id}", "/login"],
        "warning": "LAB ONLY - contains intentional vulnerabilities",
    }

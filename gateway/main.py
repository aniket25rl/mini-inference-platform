"""Gateway for mini-inference-platform.

The API talks to the model through the OpenAI-compatible chat endpoint,
so the same code works against Ollama (local, now) and vLLM (EC2, later).
Just point MODEL_API_URL at the other server:

    MODEL_API_URL=http://localhost:11434/v1   (Ollama, default)
    MODEL_API_URL=http://<ec2-ip>:8000/v1      (vLLM on g4dn.xlarge)

Run:
    ollama run llama3.2            # terminal 1: keep the model running
    uvicorn main:app --port 8000   # terminal 2: start this API
"""

import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

BASE_URL = os.environ.get("MODEL_API_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("MODEL", "llama3.2")

app = FastAPI(title="mini-inference-platform gateway", version="0.1.0")


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)


class GenerateResponse(BaseModel):
    answer: str
    model: str


@app.get("/health")
def health() -> dict:
    """Is the model server reachable? 503 if the model is down."""
    try:
        r = httpx.get(f"{BASE_URL}/models", timeout=2.0)
        r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="model unavailable")
    return {"status": "ok", "model": MODEL}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    """One prompt in, one answer out. Empty prompts are rejected (400)."""
    prompt = req.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="prompt must not be empty")
    try:
        r = httpx.post(
            f"{BASE_URL}/chat/completions",
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
            timeout=120.0,
        )
        r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="model unavailable")
    answer = r.json()["choices"][0]["message"]["content"]
    return GenerateResponse(answer=answer, model=MODEL)

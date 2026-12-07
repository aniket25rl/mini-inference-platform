# Gateway

The control plane of the platform: a FastAPI service in front of the
model server. It owns the request contract (validation), clean error
handling, and a swappable backend — the model server behind it can be
Ollama today and vLLM tomorrow, because both speak the OpenAI-compatible
chat API.

## Run it

```
ollama run llama3.2            # terminal 1
pip install -r requirements.txt
uvicorn main:app --port 8000   # terminal 2
```

Point at vLLM instead of Ollama with one env var:

```
MODEL_API_URL=http://<ec2-ip>:8000/v1 MODEL=Qwen/Qwen2.5-1.5B-Instruct \
  uvicorn main:app --port 8000
```

## Endpoints

- `GET /health` — 200 with the model name when the model server is
  reachable, 503 `model unavailable` when it is not.
- `POST /generate` — `{"prompt": "..."}` in, `{"answer": "...", "model":
  "..."}` out. A blank prompt is a 400; a down model server is a 503.

## Tests

```
pip install pytest
python -m pytest tests -q
```

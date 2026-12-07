# mini-inference-platform

A small, production-style LLM inference platform — a miniature version of
what teams like Baseten run. Built to learn ML infrastructure properly and
to show it: every component maps to a real job on an inference platform,
and the README carries measured numbers, not claims.

## What it is

```
                         ┌──────────────────┐
  client ──► gateway ──► │  model server     │  (vLLM, OpenAI-compatible API)
  (curl / app)  FastAPI  │  Qwen2.5-1.5B     │
                         └──────────────────┘
                              ▲ metrics
                         Prometheus + Grafana
```

| Piece | What it proves | Status |
|---|---|---|
| Serving engine (vLLM) | Model serving, continuous batching, KV-cache (PagedAttention) | Phase 2 |
| Gateway / control plane (`gateway/`) | Inference orchestration: routing, validation, error handling | Phase 1 — done |
| Kubernetes deployment (`k8s/`) | GPU scheduling, autoscaling, rolling model updates | Phase 3 |
| Observability | Latency p50/p95/p99, tokens/sec, KV-cache utilisation, cost | Phase 2–3 |
| Benchmarks (`benchmarks/`) | Load tests with published numbers | Phase 2 |

## Quickstart — Phase 1 (runs on a laptop, no GPU needed)

Terminal 1 — run the model locally:

```
ollama run llama3.2
```

Terminal 2 — start the gateway:

```
cd gateway
pip install -r requirements.txt
uvicorn main:app --port 8000
```

Try it:

```
curl http://localhost:8000/health
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Write a haiku about a cat sitting on a computer"}'
```

The gateway talks to the model over the OpenAI-compatible chat endpoint,
so the same code points at vLLM on an EC2 GPU box later by changing one
env var — see `gateway/README.md`.

## Benchmarks

Measured with `benchmarks/vllm-benchmark.py` (targets, to be confirmed
once Phase 2 runs):

| Setup | 1 request | 8 concurrent |
|---|---|---|
| vLLM, Qwen2.5-1.5B, T4 (g4dn.xlarge) | ~61 tok/s | ~242 tok/s |

## Roadmap

- **Phase 1** — gateway + failure handling + tests + CI (this repo now)
- **Phase 2** — vLLM on EC2 g4dn.xlarge, benchmark numbers, Prometheus
  metrics, Grafana dashboard
- **Phase 3** — Kubernetes: GPU scheduling, autoscaling on queue depth,
  rolling model updates, multi-model routing
- **Stretch** — fractional GPU serving (MIG / time-slicing), a Go
  component in the gateway

## Tech

Python, FastAPI, vLLM, Docker, Kubernetes, Prometheus, Grafana, GitHub
Actions. The model is [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct).

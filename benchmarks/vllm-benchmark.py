#!/usr/bin/env python3
"""vLLM throughput check for Aniket's AI-infra session.

Run on the MacBook Air (not on the EC2 box) once vLLM is serving on the
g4dn.xlarge instance. Usage:
    EC2_IP=<public-ip> python3 vllm-benchmark.py
The instance must allow TCP 8000 from your IP (security group), and
vLLM must be serving Qwen/Qwen2.5-1.5B-Instruct on port 8000.
"""
import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = f"http://{os.environ['EC2_IP']}:8000/v1"
MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
PROMPT = "Write a haiku about a cat sitting on a computer"


def one_request():
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 120,
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/chat/completions", data=body,
        headers={"Content-Type": "application/json"})
    start = time.time()
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    elapsed = time.time() - start
    tokens = data["usage"]["completion_tokens"]
    return elapsed, tokens, data["choices"][0]["message"]["content"].strip()


if __name__ == "__main__":
    # 1 request: baseline latency and tokens/sec
    elapsed, tokens, text = one_request()
    print(f"1 request: {tokens} tokens in {elapsed:.2f}s "
          f"= {tokens / elapsed:.1f} tok/s")
    print("Answer:", text, "\n")

    # 8 requests at once: continuous batching in action.
    # Throughput should climb while per-request latency grows.
    start = time.time()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: one_request(), range(8)))
    total = time.time() - start
    total_tokens = sum(r[1] for r in results)
    avg_latency = sum(r[0] for r in results) / len(results)
    print(f"8 concurrent: {total_tokens} tokens in {total:.2f}s wall time "
          f"= {total_tokens / total:.1f} tok/s overall, "
          f"avg per-request latency {avg_latency:.2f}s")
    print("Also check the vLLM startup log for KV-cache memory — "
          "that is PagedAttention in action.")

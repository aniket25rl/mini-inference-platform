"""Tests for the gateway. The model server is mocked out; these tests
check the gateway's own behaviour: validation, error mapping, and
response shape."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from main import app  # noqa: E402

client = TestClient(app, raise_server_exceptions=False)


def _ok_models_response():
    mock = MagicMock()
    mock.raise_for_status.return_value = None
    return mock


def _ok_completion_response():
    mock = MagicMock()
    mock.raise_for_status.return_value = None
    mock.json.return_value = {
        "choices": [{"message": {"content": "Soft paws tap keys slow."}}]
    }
    return mock


def test_health_ok():
    with patch("main.httpx.get", return_value=_ok_models_response()):
        r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_health_model_down():
    with patch("main.httpx.get", side_effect=httpx.HTTPError("down")):
        r = client.get("/health")
    assert r.status_code == 503
    assert r.json()["detail"] == "model unavailable"


def test_generate_ok():
    with patch("main.httpx.post", return_value=_ok_completion_response()):
        r = client.post("/generate", json={"prompt": "Write a haiku."})
    assert r.status_code == 200
    assert r.json()["answer"] == "Soft paws tap keys slow."


def test_generate_blank_prompt_is_400():
    r = client.post("/generate", json={"prompt": "   "})
    assert r.status_code == 400


def test_generate_empty_prompt_is_422():
    r = client.post("/generate", json={"prompt": ""})
    assert r.status_code == 422


def test_generate_model_down_is_503():
    with patch("main.httpx.post", side_effect=httpx.HTTPError("down")):
        r = client.post("/generate", json={"prompt": "Write a haiku."})
    assert r.status_code == 503

"""Shared test setup: every outgoing HTTP call goes through a mock transport (no real network, no real keys)."""
import pathlib
import sys

import httpx
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import main  # noqa: E402  (loads .env; the fixture below removes the keys again)
from services import scoring  # noqa: E402
from services.satellite import satellite_service  # noqa: E402

LLM_HOSTS = {"api.groq.com": "groq", "generativelanguage.googleapis.com": "gemini"}


class MockNet:
    """Routes requests by host. Weather / geocoding behave as offline; LLM replies are set per test."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.groq = None  # callable(request) -> httpx.Response, or None = HTTP 500
        self.gemini = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        host = request.url.host
        self.calls.append(host)
        provider = LLM_HOSTS.get(host)
        if provider:
            responder = getattr(self, provider)
            return responder(request) if responder else httpx.Response(500, json={"error": "mock failure"})
        return httpx.Response(503, json={"error": "offline in tests"})

    def llm_calls(self) -> list[str]:
        return [LLM_HOSTS[h] for h in self.calls if h in LLM_HOSTS]


@pytest.fixture
def net(monkeypatch):
    for key in ("GROQ_API_KEY", "GEMINI_API_KEY", "GROQ_MODEL", "GEMINI_MODEL"):
        monkeypatch.delenv(key, raising=False)
    mock = MockNet()
    satellite_service._client = httpx.AsyncClient(transport=httpx.MockTransport(mock.handler))
    satellite_service.climate_cache.clear()
    satellite_service.geo_cache.clear()
    scoring._llm_cache.clear()
    main._hits.clear()
    yield mock
    satellite_service._client = None


@pytest.fixture
def client(net):
    from fastapi.testclient import TestClient

    with TestClient(main.app) as c:
        yield c


def groq_reply(text: str):
    return lambda request: httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": text}}]})


def gemini_reply(text: str):
    return lambda request: httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": text}]}}]})

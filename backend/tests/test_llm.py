"""LLM summary chain: Groq first, then Gemini, then the deterministic text (all HTTP mocked)."""
import asyncio

import httpx

from conftest import gemini_reply, groq_reply
from data.wilayas import WILAYAS_BY_CODE
from services import scoring

GROQ_TEXT = "Groq summary: Adrar has excellent irradiance for a 4.5 MW solar farm connected to the Sonelgaz grid."
GEMINI_TEXT = "Gemini summary: Adrar has excellent irradiance for a 4.5 MW solar farm connected to the Sonelgaz grid."

PLAN = {"projectType": "SOLAR_FARM", "title": "Utility-scale solar PV farm", "summary": "Deterministic summary."}
SCORES = {"solar": 82, "wind": 40, "waterShield": 15, "wildfireRisk": 20}
SIM = {"capacityMw": 4.5, "annualNaturalGasSavedM3": 1_000_000, "paybackYears": 12.4}


def run(lang="en"):
    return asyncio.run(scoring.enrich_summary(PLAN, WILAYAS_BY_CODE["01"], SCORES, SIM, lang))


def keys(monkeypatch, groq=True, gemini=True):
    if groq:
        monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    if gemini:
        monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")


def test_groq_ok(net, monkeypatch):
    keys(monkeypatch)
    net.groq = groq_reply(GROQ_TEXT)
    assert run() == (GROQ_TEXT, "groq", scoring.DEFAULT_GROQ_MODEL)
    assert net.llm_calls() == ["groq"]  # Gemini is not called when Groq answers


def test_groq_fails_then_gemini(net, monkeypatch):
    keys(monkeypatch)
    net.groq = None  # HTTP 500
    net.gemini = gemini_reply(GEMINI_TEXT)
    assert run() == (GEMINI_TEXT, "gemini", scoring.DEFAULT_GEMINI_MODEL)
    assert net.llm_calls() == ["groq", "gemini"]


def test_groq_timeout_then_gemini(net, monkeypatch):
    keys(monkeypatch)

    def timeout(request):
        raise httpx.ReadTimeout("mock timeout", request=request)

    net.groq = timeout
    net.gemini = gemini_reply(GEMINI_TEXT)
    assert run()[1] == "gemini"


def test_both_fail_gives_deterministic(net, monkeypatch):
    keys(monkeypatch)
    assert run() is None
    assert net.llm_calls() == ["groq", "gemini"]


def test_too_short_answer_is_rejected(net, monkeypatch):
    keys(monkeypatch, gemini=False)
    net.groq = groq_reply("ok")
    assert run() is None


def test_no_keys_no_calls(net):
    assert run() is None
    assert net.llm_calls() == []


def test_only_gemini_configured(net, monkeypatch):
    keys(monkeypatch, groq=False)
    net.gemini = gemini_reply(GEMINI_TEXT)
    assert run()[1] == "gemini"
    assert net.llm_calls() == ["gemini"]


def test_keys_sent_only_in_headers(net, monkeypatch):
    keys(monkeypatch)
    seen = {}

    def capture(request):
        seen["auth"] = request.headers.get("authorization")
        seen["url"] = str(request.url)
        return groq_reply(GROQ_TEXT)(request)

    net.groq = capture
    run()
    assert seen["auth"] == "Bearer test-groq-key"
    assert "test-groq-key" not in seen["url"]


def test_endpoint_labels_llm_summary(client, net, monkeypatch):
    keys(monkeypatch)
    net.groq = groq_reply(GROQ_TEXT)
    d = client.post("/api/analyze", json={"lat": 27.87, "lon": -0.28, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": "en"}).json()
    assert d["plan"]["rationale"] == GROQ_TEXT
    assert d["plan"]["summarySource"] == {"kind": "llm", "provider": "groq", "model": scoring.DEFAULT_GROQ_MODEL}

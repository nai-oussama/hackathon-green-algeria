"""Endpoints, CORS and rate limiting (weather and geocoding are offline: the engine uses its fallbacks)."""
import main

ADRAR = {"lat": 27.87, "lon": -0.28, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": "en"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["service"] == "MAWRED Geo-AI Engine"
    assert body["version"].startswith("mawred-")
    assert body["llm_providers"] == []  # no keys in tests


def test_analyze_returns_bounded_scores_and_rule_based_summary(client, net):
    r = client.post("/api/analyze", json=ADRAR)
    assert r.status_code == 200, r.text
    d = r.json()
    for key in ("solar", "wind", "waterShield", "wildfireRisk", "overallSustainability"):
        assert 0 <= d["scores"][key] <= 100
    assert d["location"]["wilayaCode"] == "01"
    assert d["plan"]["summarySource"] == {"kind": "rules", "provider": None, "model": None}
    assert d["metrics"]["source"] == "fallback"  # weather was offline
    assert net.llm_calls() == []


def test_analyze_is_deterministic(client):
    a = client.post("/api/analyze", json=ADRAR).json()
    main.satellite_service.climate_cache.clear()
    b = client.post("/api/analyze", json=ADRAR).json()
    assert a["scores"] == b["scores"]
    assert a["plan"]["type"] == b["plan"]["type"]


def test_analyze_knows_the_new_2026_wilayas(client):
    d = client.post("/api/analyze", json={**ADRAR, "lat": 35.213, "lon": 4.181}).json()  # Bou Saâda
    assert d["location"]["wilayaCode"] == "68"


def test_analyze_rejects_invalid_payload(client):
    r = client.post("/api/analyze", json={"lat": "north"})
    assert r.status_code == 422
    assert r.json()["error"] == "validation_error"


def test_compare(client):
    r = client.post(
        "/api/compare",
        json={"pinA": {"lat": 27.87, "lon": -0.28}, "pinB": {"lat": 36.71, "lon": 4.05}, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": "fr"},
    )
    assert r.status_code == 200, r.text
    c = r.json()["comparison"]
    assert c["overallWinner"] in ("A", "B", "tie")
    assert c["distanceKm"] > 900


def test_presets(client):
    r = client.get("/api/presets", params={"lang": "ar"})
    assert r.status_code == 200
    presets = r.json()["presets"]
    assert presets and all(p["wilayaCode"] for p in presets)


def test_rate_limit(client, monkeypatch):
    monkeypatch.setattr(main, "RATE_LIMIT_PER_MIN", 3)
    codes = [client.post("/api/analyze", json={}).status_code for _ in range(5)]
    assert codes[:3] == [422, 422, 422]
    assert codes[3:] == [429, 429]
    assert client.get("/health").status_code == 200  # other routes are not limited


def test_cors_allows_only_the_frontend(client):
    ok = client.options("/api/analyze", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    bad = client.options("/api/analyze", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in bad.headers

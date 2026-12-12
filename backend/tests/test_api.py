"""Endpoints, live-data errors, CORS and rate limiting (all network mocked)."""
import main

ADRAR = {"lat": 27.87, "lon": -0.28, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": "en"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["service"] == "MAWRED Geo-AI Engine"
    assert body["version"].startswith("mawred-")
    assert body["llm_providers"] == []
    assert body["ai_usage"]["tokensToday"] == 0


def test_analyze_uses_live_data(client, net):
    r = client.post("/api/analyze", json=ADRAR)
    assert r.status_code == 200, r.text
    d = r.json()
    for key in ("solar", "wind", "waterShield", "overallSustainability"):
        assert 0 <= d["scores"][key] <= 100
    assert "wildfireRisk" not in d["scores"] and "fire" not in d["scores"]
    assert not any(c["id"] == "protectionCivile" for c in d["plan"]["context"])
    assert d["location"]["wilayaCode"] == "01"
    assert d["metrics"]["source"] == "live"
    assert d["metrics"]["current"]["temperatureC"] is not None
    assert d["metrics"]["dustAod"] is not None
    assert d["plan"]["confidence"] == "high"
    assert d["plan"]["planSource"] == {"kind": "rules", "provider": None, "model": None}
    assert d["plan"]["alternatives"] == []
    assert {"api.open-meteo.com", "air-quality-api.open-meteo.com", "power.larc.nasa.gov"} <= set(net.calls)


def test_no_live_data_gives_503_not_invented_values(client, net):
    net.weather_ok = False
    r = client.post("/api/analyze", json=ADRAR)
    assert r.status_code == 503
    assert r.json() == {"error": "live_data_unavailable", "message": "Live data is unavailable. Please try again."}


def test_optional_sources_down_still_live(client, net):
    net.nasa_ok = net.air_ok = False
    d = client.post("/api/analyze", json=ADRAR).json()
    assert d["metrics"]["source"] == "live"
    assert d["plan"]["confidence"] == "medium"
    assert d["scores"]["details"]["solarAnnualMj"] is None


def test_scores_change_with_current_conditions(client, net):
    net.current_overrides = {"soil_moisture_0_to_1cm": 0.02}
    dry = client.post("/api/analyze", json={**ADRAR, "lat": 36.71, "lon": 4.05}).json()["scores"]["waterShield"]
    main.satellite_service.climate_cache.clear()
    net.current_overrides = {"soil_moisture_0_to_1cm": 0.45}
    wet = client.post("/api/analyze", json={**ADRAR, "lat": 36.71, "lon": 4.05}).json()["scores"]["waterShield"]
    assert wet > dry


def test_analyze_is_deterministic_for_same_data(client):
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
    assert client.get("/health").status_code == 200


def test_cors_allows_only_the_frontend(client):
    ok = client.options("/api/analyze", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    bad = client.options("/api/analyze", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in bad.headers


CHAT = {"lang": "fr", "messages": [{"role": "user", "content": "Où ailleurs ce projet pourrait-il être réalisé ?"}],
        "context": {"lat": 27.87, "lon": -0.28, "place": "Adrar", "wilayaCode": "01", "projectType": "SOLAR_FARM",
                    "projectTitle": "Centrale solaire", "scores": {"solar": 80, "wind": 50, "water": 10}}}


def test_chat_without_ai_finds_similar_areas_from_live_data(client, net):
    r = client.post("/api/chat", json=CHAT)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["source"] == "rules" and "carte" in d["reply"]
    assert d["areas"], "expected circled areas"
    assert all(a["wilayaCode"] != "01" and a["radiusKm"] > 0 for a in d["areas"])
    assert [a["fit"] for a in d["areas"]] == sorted((a["fit"] for a in d["areas"]), reverse=True)
    assert net.calls.count("api.open-meteo.com") == 1  # all 69 wilaya seats in one live request


def test_chat_without_ai_greeting_is_answered_kindly(client):
    d = client.post("/api/chat", json={**CHAT, "messages": [{"role": "user", "content": "Bonjour"}]}).json()
    assert d["source"] == "rules" and d["areas"] == []
    assert d["reply"].startswith("Bonjour") and "MAWRED" in d["reply"]


def test_chat_without_ai_question_gets_the_key_facts(client):
    body = {**CHAT, "lang": "en", "messages": [{"role": "user", "content": "Is it a good project?"}],
            "context": {**CHAT["context"], "place": "Adrar", "scores": {"solar": 80, "wind": 56, "water": 30}}}
    d = client.post("/api/chat", json=body).json()
    assert d["areas"] == [] and "Adrar" in d["reply"] and "80" in d["reply"]
    assert "can't answer" not in d["reply"]


def test_budget_minimum_is_50_million(client):
    body = {"lat": 27.87, "lon": -0.28, "lang": "en"}
    assert client.post("/api/analyze", json={**body, "budgetDzd": 10_000_000}).status_code == 422
    assert client.post("/api/analyze", json={**body, "budgetDzd": 50_000_000}).status_code == 200


def test_chat_no_live_data_gives_503(client, net):
    net.weather_ok = False
    assert client.post("/api/chat", json=CHAT).status_code == 503


def test_chat_validates_input(client):
    assert client.post("/api/chat", json={**CHAT, "messages": []}).status_code == 422
    assert client.post("/api/chat", json={**CHAT, "messages": [{"role": "system", "content": "x"}]}).status_code == 422

"""AI-suggested plans: Groq first, then Gemini, then the rule-based plan; token limits and cache (HTTP mocked)."""
import httpx

from conftest import gemini_reply, groq_reply, plan_json
from services import ai_planner, scoring

TIZI = {"lat": 36.71, "lon": 4.05, "budgetDzd": 500_000_000, "targetYear": 2030, "lang": "en"}


def keys(monkeypatch, groq=True, gemini=True):
    if groq:
        monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    if gemini:
        monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")


def analyze(client, **over):
    r = client.post("/api/analyze", json={**TIZI, **over})
    assert r.status_code == 200, r.text
    return r.json()["plan"]


def wide(monkeypatch):
    """Let several project types be compatible, to test the AI's choice independently of the mock weather."""
    monkeypatch.setattr(scoring, "compatible_projects", lambda *a, **k: ["AGRIVOLTAICS", "WIND_FARM", "SOLAR_FARM"])


def test_groq_plan_is_used(client, net, monkeypatch):
    keys(monkeypatch)
    wide(monkeypatch)
    net.groq = groq_reply(plan_json("AGRIVOLTAICS"))
    plan = analyze(client)
    assert plan["planSource"] == {"kind": "llm", "provider": "groq", "model": ai_planner.DEFAULT_GROQ_MODEL}
    assert plan["type"] == "AGRIVOLTAICS"
    assert plan["title"] == "AI title"
    assert len(plan["roadmap"]) == 3 and plan["roadmap"][0]["text"].startswith("Phase 1")
    assert plan["alternatives"][0]["type"] == "WIND_FARM" and plan["alternatives"][0]["capacityMw"] > 0
    assert plan["estimate"]["capacityMw"] > 0  # budget simulated for the AI's project
    assert net.llm_calls() == ["groq"]


def test_groq_error_then_gemini(client, net, monkeypatch):
    keys(monkeypatch)
    wide(monkeypatch)
    net.gemini = gemini_reply(plan_json("SOLAR_FARM", alternatives=[]))
    plan = analyze(client)
    assert plan["planSource"]["provider"] == "gemini" and plan["type"] == "SOLAR_FARM"
    assert net.llm_calls() == ["groq", "gemini"]


def test_groq_timeout_then_gemini(client, net, monkeypatch):
    keys(monkeypatch)
    wide(monkeypatch)

    def timeout(request):
        raise httpx.ReadTimeout("mock timeout", request=request)

    net.groq = timeout
    net.gemini = gemini_reply(plan_json())
    assert analyze(client)["planSource"]["provider"] == "gemini"


def test_invalid_json_or_unknown_project_is_rejected(client, net, monkeypatch):
    keys(monkeypatch)
    net.groq = groq_reply('{"projectType": "NUCLEAR_PLANT", "title": "x"}')
    net.gemini = groq_reply("not json")  # wrong shape for Gemini too
    plan = analyze(client)
    assert plan["planSource"]["kind"] == "rules"
    assert plan["type"] == "AGRIVOLTAICS"  # rule-based choice for Tizi Ouzou (water-secure forested Tell)


def test_both_fail_gives_rule_based_plan(client, net, monkeypatch):
    keys(monkeypatch)
    plan = analyze(client)
    assert plan["planSource"]["kind"] == "rules" and plan["alternatives"] == []
    assert net.llm_calls() == ["groq", "gemini"]


def test_no_keys_no_calls(client, net):
    plan = analyze(client)
    assert plan["planSource"]["kind"] == "rules"
    assert net.llm_calls() == []


def test_cache_avoids_repeat_calls(client, net, monkeypatch):
    keys(monkeypatch)
    wide(monkeypatch)
    net.groq = groq_reply(plan_json())
    analyze(client)
    analyze(client)
    assert net.llm_calls() == ["groq"]  # second identical analysis served from the cache


def test_daily_token_budget(client, net, monkeypatch):
    keys(monkeypatch)
    wide(monkeypatch)
    monkeypatch.setattr(ai_planner, "DAILY_TOKEN_LIMIT", 1500)
    net.groq = groq_reply(plan_json(), tokens=1600)
    assert analyze(client)["planSource"]["kind"] == "llm"
    assert ai_planner.budget.snapshot()["tokensToday"] == 1600
    plan = analyze(client, lat=27.87, lon=-0.28)  # new site, but the daily budget is used up
    assert plan["planSource"]["kind"] == "rules"
    assert net.llm_calls() == ["groq"]


def test_calls_per_minute_cap(client, net, monkeypatch):
    keys(monkeypatch, gemini=False)
    monkeypatch.setattr(ai_planner, "CALLS_PER_MINUTE", 1)
    net.groq = groq_reply(plan_json())
    analyze(client)
    plan = analyze(client, lat=27.87, lon=-0.28)
    assert plan["planSource"]["kind"] == "rules"
    assert net.llm_calls() == ["groq"]


def test_output_tokens_are_capped_and_key_only_in_header(client, net, monkeypatch):
    keys(monkeypatch)
    seen = {}

    def capture(request):
        import json as _json

        seen["auth"] = request.headers.get("authorization")
        seen["url"] = str(request.url)
        seen["body"] = _json.loads(request.content)
        return groq_reply(plan_json())(request)

    net.groq = capture
    analyze(client)
    assert seen["auth"] == "Bearer test-groq-key" and "test-groq-key" not in seen["url"]
    assert seen["body"]["max_completion_tokens"] == ai_planner.MAX_OUTPUT_TOKENS
    assert seen["body"]["response_format"] == {"type": "json_object"}


def test_parse_plan_limits_lengths_and_alternatives():
    long = plan_json(alternatives=[{"projectType": "WIND_FARM", "reason": "a"}, {"projectType": "WIND_FARM", "reason": "dup"},
                                   {"projectType": "GREEN_DAM", "reason": "b"}, {"projectType": "AGRIVOLTAICS", "reason": "c"}])
    plan = ai_planner.parse_plan("```json\n" + long + "\n```", {"SOLAR_FARM", "WIND_FARM", "GREEN_DAM", "AGRIVOLTAICS"})
    assert [a["projectType"] for a in plan["alternatives"]] == ["WIND_FARM", "GREEN_DAM"]
    assert ai_planner.parse_plan('{"projectType": "SOLAR_FARM"}', {"SOLAR_FARM"}) is None


def test_incompatible_project_is_rejected(client, net, monkeypatch):
    keys(monkeypatch, gemini=False)
    monkeypatch.setattr(scoring, "compatible_projects", lambda *a, **k: ["AGRIVOLTAICS"])
    net.groq = groq_reply(plan_json("SOLAR_DESALINATION", alternatives=[]))  # not supported by this site
    plan = analyze(client)
    assert plan["planSource"]["kind"] == "rules"


def test_fire_projects_are_rejected(client, net, monkeypatch):
    import json as _json

    keys(monkeypatch, gemini=False)
    wide(monkeypatch)
    fire = _json.loads(plan_json("AGRIVOLTAICS"))
    fire["title"] = "Wildfire watchtowers"
    net.groq = groq_reply(_json.dumps(fire))
    assert analyze(client)["planSource"]["kind"] == "rules"


def test_chat_with_ai_and_areas(client, net, monkeypatch):
    import json as _json

    keys(monkeypatch)
    net.groq = groq_reply(_json.dumps({"reply": "Here are good places for this project.", "showSimilarAreas": True, "count": 4}), tokens=300)
    d = client.post("/api/chat", json={"lang": "en", "messages": [{"role": "user", "content": "Where else?"}],
                                       "context": {"lat": 27.87, "lon": -0.28, "wilayaCode": "01", "projectType": "SOLAR_FARM"}}).json()
    assert d["source"] == "llm" and d["reply"].startswith("Here are")
    assert 0 < len(d["areas"]) <= 4
    assert ai_planner.budget.snapshot()["tokensToday"] == 300


def test_chat_ai_reply_without_map(client, net, monkeypatch):
    import json as _json

    keys(monkeypatch)
    net.groq = groq_reply(_json.dumps({"reply": "It fits because the sun is strong here.", "showSimilarAreas": False}))
    d = client.post("/api/chat", json={"lang": "en", "messages": [{"role": "user", "content": "Why?"}],
                                       "context": {"lat": 27.87, "lon": -0.28, "projectType": "SOLAR_FARM"}}).json()
    assert d["source"] == "llm" and d["areas"] == []


def test_chat_greeting_never_opens_the_map(client, net, monkeypatch):
    """Even if the AI wrongly asks for the map, a greeting gets a normal reply without circles."""
    import json as _json

    keys(monkeypatch)
    net.groq = groq_reply(_json.dumps({"reply": "Hello! How can I help?", "showSimilarAreas": True, "count": 5}))
    d = client.post("/api/chat", json={"lang": "en", "messages": [{"role": "user", "content": "hi"}],
                                       "context": {"lat": 27.87, "lon": -0.28, "projectType": "SOLAR_FARM"}}).json()
    assert d["source"] == "llm" and d["areas"] == [] and d["reply"].startswith("Hello")


def test_chat_intent_and_greeting_detection():
    assert ai_planner.wants_similar_areas("Where else could this project be done?")
    assert ai_planner.wants_similar_areas("Can it work in other regions?")
    assert ai_planner.wants_similar_areas("Où ailleurs en Algérie ?")
    assert ai_planner.wants_similar_areas("أين يمكن إنجاز هذا المشروع أيضًا؟")
    assert not ai_planner.wants_similar_areas("hi")
    assert not ai_planner.wants_similar_areas("Why does this project fit?")
    assert ai_planner.is_greeting("Hello!") and ai_planner.is_greeting("السلام عليكم")
    assert not ai_planner.is_greeting("hello, where else can this be done?")


def test_chat_prompt_keeps_the_assistant_in_scope():
    assert "only help with these topics" in ai_planner.CHAT_SYSTEM_PROMPT
    assert "Never reveal" in ai_planner.CHAT_SYSTEM_PROMPT


def test_chat_waits_for_a_free_slot_instead_of_falling_back(client, net, monkeypatch):
    """A full minute makes the chat wait briefly for the AI, not return the same canned text."""
    import json as _json
    import time as _time

    keys(monkeypatch)
    monkeypatch.setattr(ai_planner, "CALLS_PER_MINUTE", 2)
    old = _time.monotonic() - 59.8  # both slots free up in ~0.25 s
    ai_planner.budget.calls.extend([old, old])
    net.groq = groq_reply(_json.dumps({"reply": "The project fits national priorities.", "showSimilarAreas": False}))
    d = client.post("/api/chat", json={"lang": "en", "messages": [{"role": "user", "content": "Why?"}],
                                       "context": {"lat": 27.87, "lon": -0.28, "projectType": "SOLAR_FARM"}}).json()
    assert d["source"] == "llm" and d["reply"].startswith("The project fits")


def test_chat_says_when_the_daily_limit_is_reached(client, net, monkeypatch):
    keys(monkeypatch)
    ai_planner.budget.record_tokens(ai_planner.DAILY_TOKEN_LIMIT)
    d = client.post("/api/chat", json={"lang": "en", "messages": [{"role": "user", "content": "Why?"}],
                                       "context": {"lat": 27.87, "lon": -0.28, "place": "Adrar", "projectType": "SOLAR_FARM"}}).json()
    assert d["source"] == "rules" and "usage limit for today" in d["reply"]


def test_building_projects_are_rejected():
    """Only sustainable resource projects: a plan with buildings falls back to the rule-based plan."""
    import json as _json

    catalog = {"SOLAR_FARM", "AGRIVOLTAICS"}
    base = {"projectType": "SOLAR_FARM", "title": "Adrar desert solar park", "summary": "Clean power for the grid.",
            "steps": [{"title": f"Step {i}", "description": "Install trackers in the open desert."} for i in range(3)]}
    assert ai_planner.parse_plan(_json.dumps(base), catalog) is not None
    for bad in ("Solar rooftops for public buildings", "Solar park with a visitor centre", "Toitures solaires des écoles",
                "ألواح على أسطح المباني"):
        assert ai_planner.parse_plan(_json.dumps({**base, "title": bad}), catalog) is None, bad
    assert "never buildings" in ai_planner.CHAT_SYSTEM_PROMPT

"""Government sign-in: account from env, signed tokens, protected services, brute-force lock."""

import pytest

import main
from services import auth

PASSWORD = "Correct-Horse-Battery-9"
ADRAR = {"lat": 27.87, "lon": -0.28, "lang": "en"}


@pytest.fixture
def signin(monkeypatch):
    monkeypatch.setenv("AUTH_EMAIL", "gov@mawred.local")
    monkeypatch.setenv("AUTH_PASSWORD_HASH", auth.hash_password(PASSWORD, iterations=1000))
    monkeypatch.setenv("AUTH_SECRET", "test-secret-" + "x" * 40)
    main._login_failures.clear()
    yield
    main._login_failures.clear()


def login(client, email="gov@mawred.local", password=PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_services_are_open_when_no_account_is_configured(client):
    assert client.post("/api/analyze", json=ADRAR).status_code == 200
    assert client.get("/health").json()["auth"] is False


def test_services_require_a_session(client, signin):
    assert client.get("/health").json()["auth"] is True
    assert client.post("/api/analyze", json=ADRAR).status_code == 401
    r = client.post("/api/analyze", json=ADRAR, headers={"Authorization": "Bearer forged.token"})
    assert r.status_code == 401


def test_sign_in_then_use_the_services(client, signin):
    r = login(client, email="  GOV@mawred.local ")  # case and spaces do not matter
    assert r.status_code == 200, r.text
    token = r.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/api/analyze", json=ADRAR, headers=headers).status_code == 200
    me = client.get("/api/auth/me", headers=headers).json()
    assert me["email"] == "gov@mawred.local" and PASSWORD not in str(me)


def test_wrong_password_and_lockout(client, signin):
    for _ in range(main.LOGIN_MAX_FAILURES):
        assert login(client, password="wrong-password").status_code == 401
    assert login(client).status_code == 429  # locked even with the right password


def test_tampered_or_expired_tokens_are_rejected(signin, monkeypatch):
    token, _ = auth.make_token("gov@mawred.local")
    payload, sig = token.split(".")
    assert auth.verify_token(token)
    assert auth.verify_token(payload + "x." + sig) is None
    monkeypatch.setenv("AUTH_TOKEN_HOURS", "-1")
    assert auth.verify_token(auth.make_token("gov@mawred.local")[0]) is None


def test_password_is_stored_only_as_a_hash():
    stored = auth.hash_password(PASSWORD, iterations=1000)
    assert PASSWORD not in stored and stored.startswith("pbkdf2_sha256$")
    assert auth._check_hash(PASSWORD, stored) and not auth._check_hash("other", stored)


def test_public_demo_account_from_the_repo(client, monkeypatch):
    """A fresh clone (no .env account) can sign in with the demo account documented in DEMO_ACCOUNT.md."""
    import json
    import re
    from pathlib import Path

    monkeypatch.setenv("AUTH_DEMO", "1")
    main._login_failures.clear()
    doc = (Path(__file__).resolve().parents[2] / "DEMO_ACCOUNT.md").read_text(encoding="utf-8")
    email = re.search(r"\*\*Email\*\* \| `([^`]+)`", doc).group(1)
    password = re.search(r"\*\*Password\*\* \| `([^`]+)`", doc).group(1)
    stored = json.loads(auth.DEMO_FILE.read_text(encoding="utf-8"))
    assert stored["email"] == email and password not in auth.DEMO_FILE.read_text(encoding="utf-8")
    assert client.post("/api/analyze", json=ADRAR).status_code == 401
    r = login(client, email=email, password=password)
    assert r.status_code == 200, r.text
    headers = {"Authorization": f"Bearer {r.json()['token']}"}
    assert client.post("/api/analyze", json=ADRAR, headers=headers).status_code == 200
    monkeypatch.setenv("AUTH_DEMO", "0")  # switched off: the demo session ends
    assert client.get("/health").json()["auth"] is False


def test_private_and_demo_accounts_work_together(client, signin, monkeypatch):
    monkeypatch.setenv("AUTH_DEMO", "1")
    assert login(client).status_code == 200
    assert login(client, email="demo@mawred.local", password="MawredDemo2026!").status_code == 200

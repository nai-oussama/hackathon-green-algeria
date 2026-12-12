"""Government sign-in: one account defined in backend/.env, signed session tokens.

Settings (backend/.env, never committed):
  AUTH_EMAIL          the account's email
  AUTH_PASSWORD_HASH  pbkdf2_sha256$<iterations>$<salt hex>$<hash hex>  (make it with scripts/set_password.py)
  AUTH_SECRET         random secret used to sign session tokens
  AUTH_TOKEN_HOURS    session length (default 12)
When AUTH_EMAIL is not set, sign-in is disabled and the API stays open (local development and tests).
The password itself is never stored, logged or returned.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time

ALGO = "pbkdf2_sha256"
ITERATIONS = 310_000


def enabled() -> bool:
    return bool(os.getenv("AUTH_EMAIL") and os.getenv("AUTH_PASSWORD_HASH") and os.getenv("AUTH_SECRET"))


def hash_password(password: str, *, iterations: int = ITERATIONS) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{ALGO}${iterations}${salt.hex()}${digest.hex()}"


def _check_hash(password: str, stored: str) -> bool:
    try:
        algo, iterations, salt_hex, hash_hex = stored.split("$")
        if algo != ALGO:
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations))
        return hmac.compare_digest(digest.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def check_credentials(email: str, password: str) -> bool:
    if not enabled():
        return False
    email_ok = hmac.compare_digest(email.strip().lower().encode(), os.environ["AUTH_EMAIL"].strip().lower().encode())
    password_ok = _check_hash(password, os.environ["AUTH_PASSWORD_HASH"])  # always computed: same timing either way
    return email_ok and password_ok


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(payload: str) -> str:
    return _b64(hmac.new(os.environ["AUTH_SECRET"].encode(), payload.encode(), hashlib.sha256).digest())


def make_token(email: str) -> tuple[str, int]:
    hours = float(os.getenv("AUTH_TOKEN_HOURS", "12"))
    expires = int(time.time() + hours * 3600)
    payload = _b64(json.dumps({"sub": email.strip().lower(), "exp": expires}).encode())
    return f"{payload}.{_sign(payload)}", expires


def verify_token(token: str | None) -> dict | None:
    """The token's claims if it is authentic and not expired, else None."""
    if not token or not enabled() or token.count(".") != 1:
        return None
    payload, signature = token.split(".")
    if not hmac.compare_digest(signature, _sign(payload)):
        return None
    try:
        claims = json.loads(_unb64(payload))
    except (ValueError, json.JSONDecodeError):
        return None
    if not isinstance(claims, dict) or claims.get("exp", 0) < time.time():
        return None
    if claims.get("sub") != os.environ["AUTH_EMAIL"].strip().lower():
        return None  # the account was changed: older sessions end
    return claims

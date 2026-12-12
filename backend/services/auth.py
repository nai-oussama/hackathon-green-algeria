"""Government sign-in: accounts, password check and signed session tokens.

Accounts:
  * the private account in backend/.env (never committed):
      AUTH_EMAIL          the account's email
      AUTH_PASSWORD_HASH  pbkdf2_sha256$<iterations>$<salt hex>$<hash hex>  (make it with scripts/set_password.py)
  * the public demo account in backend/demo_account.json (email + password hash only; the password is in
    DEMO_ACCOUNT.md so anyone can try the platform). Set AUTH_DEMO=0 to switch it off on a server.
Other settings:
  AUTH_SECRET         secret that signs session tokens (if missing, a random one is made at start-up:
                      sessions then end when the server restarts)
  AUTH_TOKEN_HOURS    session length (default 12)
With no account at all, sign-in is disabled and the API stays open.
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
from pathlib import Path

ALGO = "pbkdf2_sha256"
ITERATIONS = 310_000
DEMO_FILE = Path(__file__).resolve().parents[1] / "demo_account.json"
_RUNTIME_SECRET = secrets.token_hex(32)


def accounts() -> dict[str, str]:
    """email (lower case) -> password hash, for every account allowed on this server."""
    found: dict[str, str] = {}
    if os.getenv("AUTH_EMAIL") and os.getenv("AUTH_PASSWORD_HASH"):
        found[os.environ["AUTH_EMAIL"].strip().lower()] = os.environ["AUTH_PASSWORD_HASH"].strip()
    if os.getenv("AUTH_DEMO", "1") != "0" and DEMO_FILE.exists():
        try:
            demo = json.loads(DEMO_FILE.read_text(encoding="utf-8"))
            found.setdefault(str(demo["email"]).strip().lower(), str(demo["passwordHash"]).strip())
        except (ValueError, KeyError, TypeError):
            pass  # a broken demo file only disables the demo account
    return found


def enabled() -> bool:
    return bool(accounts())


def _secret() -> str:
    return os.getenv("AUTH_SECRET") or _RUNTIME_SECRET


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
    known = accounts()
    if not known:
        return False
    stored = known.get(email.strip().lower())
    # Unknown email: still compute a hash, so the answer takes the same time either way.
    password_ok = _check_hash(password, stored or next(iter(known.values())))
    return stored is not None and password_ok


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sign(payload: str) -> str:
    return _b64(hmac.new(_secret().encode(), payload.encode(), hashlib.sha256).digest())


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
    if claims.get("sub") not in accounts():
        return None  # the account was removed or changed: older sessions end
    return claims

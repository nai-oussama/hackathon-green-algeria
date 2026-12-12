"""Create or change the government sign-in account in backend/.env.

Usage (from the backend folder):
    venv\\Scripts\\python scripts/set_password.py <email>
The password is asked without being shown, stored only as a salted hash, and the session secret is
created if it is missing. Other settings in .env (API keys...) are kept unchanged and never printed.
"""

from __future__ import annotations

import getpass
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.auth import hash_password  # noqa: E402

ENV = Path(__file__).resolve().parents[1] / ".env"


def set_values(values: dict[str, str]) -> None:
    lines = ENV.read_text(encoding="utf-8").splitlines() if ENV.exists() else []
    keep = [line for line in lines if line.split("=", 1)[0].strip() not in values]
    ENV.write_text("\n".join([*keep, *(f"{k}={v}" for k, v in values.items())]) + "\n", encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2 or "@" not in sys.argv[1]:
        sys.exit("Usage: python scripts/set_password.py <email>")
    password = getpass.getpass("New password (12 characters or more): ")
    if len(password) < 12 or password != getpass.getpass("Repeat the password: "):
        sys.exit("Passwords differ or are shorter than 12 characters. Nothing was changed.")
    values = {"AUTH_EMAIL": sys.argv[1].strip(), "AUTH_PASSWORD_HASH": hash_password(password)}
    current = ENV.read_text(encoding="utf-8") if ENV.exists() else ""
    if "AUTH_SECRET=" not in current:
        values["AUTH_SECRET"] = secrets.token_hex(32)
    set_values(values)
    print(f"Sign-in account saved for {values['AUTH_EMAIL']}. Restart the backend to apply it.")


if __name__ == "__main__":
    main()

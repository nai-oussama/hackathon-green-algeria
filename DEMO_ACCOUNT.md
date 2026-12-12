# MAWRED · مورد: demo account

Use this account to try the platform: the map, the analyses, the comparison and the project assistant are
reserved for signed-in government users.

| | |
|---|---|
| **Email** | `demo@mawred.local` |
| **Password** | `MawredDemo2026!` |

1. Start the backend and the frontend (see `README.md` / `MAWRED.md`).
2. Open the site and click **Sign in** (or **Launch the map**), then enter the email and password above.

## Good to know

- This account is **public**: anyone who can read this repository can sign in with it. It is meant for demos
  and testing only.
- The server stores only a salted hash of this password (`backend/demo_account.json`), never the password itself.
- To **switch the demo account off** on a real server, add `AUTH_DEMO=0` to `backend/.env` and restart the backend.
- To create a **private** account, run `python scripts/set_password.py <email>` in the `backend` folder; it is
  saved in `backend/.env`, which is never committed.

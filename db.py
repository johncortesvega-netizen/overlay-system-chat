"""Supabase read-only connection for Overlay System Chat.

Uses only the standard library. Reads SUPABASE_URL and SUPABASE_KEY
(publishable / anon key) from Streamlit secrets. Never put a
secret / service_role key here or in the repo.
"""
import json
import urllib.request
import urllib.error


def _config(secrets):
    try:
        url = secrets.get("SUPABASE_URL", "").rstrip("/")
        key = secrets.get("SUPABASE_KEY", "")
    except Exception:
        return "", ""
    return url, key


def db_status(secrets):
    """Return (ok, message). ok=None means not configured yet."""
    url, key = _config(secrets)
    if not url or not key:
        return None, "Database not connected yet (secrets missing) — local receipts only."
    rows, err = fetch_table(secrets, "subjects", limit=100)
    if err:
        return False, f"Database connection failed: {err}"
    rows2,_=fetch_table(secrets,"myths",limit=100); return True, f"Database connected read-only · subjects={len(rows)} myths={len(rows2)} declared, not verified"


def fetch_table(secrets, table, limit=50):
    url, key = _config(secrets)
    if not url or not key:
        return [], "not configured"
    req = urllib.request.Request(
        f"{url}/rest/v1/{table}?select=*&limit={int(limit)}",
        headers={"apikey": key, "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except urllib.error.HTTPError as e:
        return [], f"HTTP {e.code}"
    except Exception as e:  # network, DNS, timeout
        return [], type(e).__name__

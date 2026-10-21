"""
Configuration loader for Cloudflare Bypass Toolkit (FlareSolverr).
Loads environment variables from .env and handles CLI arguments.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Path resolution - diarahkan ke direktori proyek lokal
BASE_DIR = Path(__file__).resolve().parent

# Load .env dari direktori proyek
env_path = BASE_DIR / ".env"
if env_path.exists():
    load_dotenv(env_path)

# FlareSolverr URL (default ke http://127.0.0.1:8191/v1)
FLARESOLVERR_URL = os.getenv("FLARESOLVERR_URL", "http://127.0.0.1:8191/v1")

# Target URL resolution: CLI Argument > .env
def get_target(require: bool = True) -> str:
    """Mendapatkan target URL dari CLI argumen atau .env."""
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        return sys.argv[1]
    target = os.getenv("TARGET_URL")
    if not target and require:
        print("[-] ERROR: TARGET_URL belum ditentukan!")
        print("    Silakan isi 'TARGET_URL=<url>' di file .env atau jalankan:")
        print("    python <script.py> <URL_TARGET>")
        sys.exit(1)
    return target or ""

TARGET = get_target(require=False)

# Direktori & File Penyimpanan Session/Cookie
SESSIONS_DIR = BASE_DIR / "sessions"
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

COOKIE_FILE = SESSIONS_DIR / "cf_cookies.txt"
SESSION_FILE = SESSIONS_DIR / "cf_session.json"

#!/usr/bin/env python3
"""
FlareSolverr Helper - Modul Penyelesai Cloudflare Challenge.
Menghubungkan ke instance FlareSolverr untuk memecahkan challenge anti-bot Cloudflare,
mengambil token 'cf_clearance' dan User-Agent, serta menyimpannya ke folder sessions/.
"""
import requests
import json
import sys
from typing import Dict, Tuple, Optional
from pathlib import Path
from config import TARGET, FLARESOLVERR_URL, COOKIE_FILE, SESSION_FILE, SESSIONS_DIR, get_target


class FlareSolverrClient:
    def __init__(self, url: str = FLARESOLVERR_URL):
        self.url = url.rstrip("/")
        self.headers = {"Content-Type": "application/json"}
        self.session_id: Optional[str] = None

    def _post(self, payload: dict) -> dict:
        try:
            response = requests.post(
                self.url,
                data=json.dumps(payload),
                headers=self.headers,
                timeout=120
            )
            return response.json()
        except requests.exceptions.ConnectionError:
            print(f"[-] Gagal terhubung ke FlareSolverr di {self.url}")
            print("    Pastikan container/service FlareSolverr sudah aktif.")
            sys.exit(1)
        except requests.exceptions.Timeout:
            print(f"[-] Request ke FlareSolverr timeout (120s).")
            sys.exit(1)

    def get_page(self, url: str, max_timeout: int = 60000) -> Tuple[Dict[str, str], str, str]:
        """
        Request GET ke target melalui FlareSolverr untuk melewati challenge Cloudflare.
        Mengembalikan (cookies, user_agent, html).
        """
        payload = {
            "cmd": "request.get",
            "url": url,
            "maxTimeout": max_timeout
        }
        result = self._post(payload)

        if result.get("status") != "ok":
            raise RuntimeError(f"FlareSolverr error: {result.get('message')}")

        solution = result["solution"]
        cookies = {c["name"]: c["value"] for c in solution.get("cookies", [])}
        user_agent = solution.get("userAgent", "")
        html = solution.get("response", "")
        return cookies, user_agent, html

    def create_session(self, session_name: str = "cf_session") -> str:
        """Membuat persistent session di FlareSolverr."""
        payload = {
            "cmd": "sessions.create",
            "session": session_name
        }
        result = self._post(payload)
        self.session_id = result.get("session")
        return self.session_id

    def get_with_session(self, url: str, max_timeout: int = 60000) -> Tuple[Dict[str, str], str, str]:
        """Request GET menggunakan persistent session yang sudah dibuat."""
        if not self.session_id:
            raise RuntimeError("Session belum dibuat. Panggil create_session() terlebih dahulu.")

        payload = {
            "cmd": "request.get",
            "url": url,
            "session": self.session_id,
            "maxTimeout": max_timeout
        }
        result = self._post(payload)

        if result.get("status") != "ok":
            raise RuntimeError(f"FlareSolverr error: {result.get('message')}")

        solution = result["solution"]
        cookies = {c["name"]: c["value"] for c in solution.get("cookies", [])}
        user_agent = solution.get("userAgent", "")
        html = solution.get("response", "")
        return cookies, user_agent, html

    def destroy_session(self):
        """Menghapus session FlareSolverr yang aktif."""
        if self.session_id:
            payload = {
                "cmd": "sessions.destroy",
                "session": self.session_id
            }
            self._post(payload)
            self.session_id = None

    def save_session(
        self,
        cookies: Dict[str, str],
        user_agent: str,
        session_file: Path = SESSION_FILE,
        cookie_file: Path = COOKIE_FILE
    ):
        """
        Menyimpan session (User-Agent + cookies) ke JSON dan header string ke TXT
        di dalam direktori output (default: sessions/).
        """
        session_path = Path(session_file)
        cookie_path = Path(cookie_file)
        session_path.parent.mkdir(parents=True, exist_ok=True)
        cookie_path.parent.mkdir(parents=True, exist_ok=True)

        # Simpan full session JSON
        session_data = {
            "user_agent": user_agent,
            "cookies": cookies
        }
        with open(session_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=2)
        print(f"[+] Full session disimpan ke {session_path}")

        # Simpan cookie header TXT untuk tools lain (curl/postman/dsb)
        cookie_header = "; ".join([f"{k}={v}" for k, v in cookies.items()])
        with open(cookie_path, "w", encoding="utf-8") as f:
            f.write(cookie_header)
        print(f"[+] Cookie header disimpan ke {cookie_path}")

    @staticmethod
    def get_requests_session(session_file: Path = SESSION_FILE) -> requests.Session:
        """
        Membaca session yang tersimpan dan mengembalikan requests.Session
        yang sudah siap pakai (dengan Cookie dan User-Agent yang cocok).
        """
        session_path = Path(session_file)
        if not session_path.exists():
            raise FileNotFoundError(f"Session file '{session_path}' tidak ditemukan.")

        with open(session_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        s = requests.Session()
        s.headers.update({
            "User-Agent": data.get("user_agent", ""),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        })
        s.cookies.update(data.get("cookies", {}))
        return s


if __name__ == "__main__":
    target = get_target(require=True)
    client = FlareSolverrClient()

    print("=" * 60)
    print(f"[*] Menghubungi FlareSolverr : {client.url}")
    print(f"[*] Target Cloudflare        : {target}")
    print(f"[*] Folder output session    : {SESSIONS_DIR}")
    print("=" * 60)

    try:
        cookies, user_agent, html = client.get_page(target)
        print(f"[+] Berhasil melewati challenge! Response size: {len(html)} bytes")
        print(f"[+] User-Agent : {user_agent}")
        print(f"[+] Cookies ({len(cookies)}): {', '.join(cookies.keys())}")
        
        has_clearance = "cf_clearance" in cookies
        print(f"[+] cf_clearance: {'DITEMUKAN' if has_clearance else 'TIDAK TERDETEKSI'}")

        # Simpan hasil session ke folder sessions/
        client.save_session(cookies, user_agent)
        print("\n[+] Selesai. Anda sekarang dapat menjalankan 'python test_cookie.py' untuk memverifikasi.")
    except Exception as e:
        print(f"[-] Terjadi kesalahan: {e}")
        sys.exit(1)

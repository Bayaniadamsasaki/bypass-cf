#!/usr/bin/env python3
import sys
import json
import asyncio
import argparse
from pathlib import Path
from typing import Dict, Tuple, Optional
import nodriver as uc

from config import TARGET, SESSION_FILE, COOKIE_FILE, SESSIONS_DIR, get_target


class BrowserBypass:
    def __init__(self, headless: bool = False, timeout: int = 45):
        self.headless = headless
        self.timeout = timeout

    async def solve(self, url: str) -> Tuple[Dict[str, str], str, str]:
        print("=" * 60)
        print(f"[*] Engine                 : Native nodriver (Direct CDP)")
        print(f"[*] Target Cloudflare      : {url}")
        print(f"[*] Mode                   : {'Headless' if self.headless else 'Visible Window'}")
        print(f"[*] Timeout Maksimal       : {self.timeout} detik")
        print("=" * 60)

        browser = await uc.start(headless=self.headless)
        try:
            page = await browser.get(url)
            print("[*] Menavigasi ke target & memantau penyelesaian Cloudflare...")

            cf_cleared = False
            user_agent = ""
            html = ""
            cookie_dict: Dict[str, str] = {}

            for elapsed in range(0, self.timeout, 2):
                await asyncio.sleep(2)
                try:
                    title = await page.evaluate("document.title")
                except Exception:
                    title = ""

                cookies = await browser.cookies.get_all()
                cookie_dict = {c.name: c.value for c in cookies}
                print(f"[{elapsed:02d}s] Title: '{title}' | Cookies: {list(cookie_dict.keys())}", flush=True)

                # Cloudflare terlewati jika cf_clearance muncul atau judul halaman bukan lagi "Just a moment..."
                has_clearance = "cf_clearance" in cookie_dict
                not_challenge = title and "Just a moment..." not in title and "Cloudflare" not in title

                if has_clearance or (not_challenge and len(cookie_dict) > 0):
                    cf_cleared = True
                    user_agent = await page.evaluate("navigator.userAgent")
                    try:
                        html = await page.get_content()
                    except Exception:
                        html = ""
                    print(f"\n[+] Berhasil melewati challenge dalam ~{elapsed + 2} detik!")
                    print(f"[+] Judul Halaman : {title}")
                    print(f"[+] User-Agent    : {user_agent}")
                    print(f"[+] Cookies ({len(cookie_dict)}): {', '.join(cookie_dict.keys())}")
                    print(f"[+] cf_clearance  : {'DITEMUKAN' if has_clearance else 'TIDAK DIPERLUKAN (Sudah Lolos)'}")
                    break

            if not cf_cleared:
                raise TimeoutError(f"Cloudflare challenge tidak terselesaikan dalam {self.timeout} detik.")

            return cookie_dict, user_agent, html

        finally:
            browser.stop()

    @staticmethod
    def save_session(
        cookies: Dict[str, str],
        user_agent: str,
        session_file: Path = SESSION_FILE,
        cookie_file: Path = COOKIE_FILE
    ):
        session_path = Path(session_file)
        cookie_path = Path(cookie_file)
        session_path.parent.mkdir(parents=True, exist_ok=True)
        cookie_path.parent.mkdir(parents=True, exist_ok=True)

        session_data = {
            "user_agent": user_agent,
            "cookies": cookies
        }
        with open(session_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=2)
        print(f"[+] Full session disimpan ke {session_path}")

        cookie_header = "; ".join([f"{k}={v}" for k, v in cookies.items()])
        with open(cookie_path, "w", encoding="utf-8") as f:
            f.write(cookie_header)
        print(f"[+] Cookie header disimpan ke {cookie_path}")


def bypass(url: Optional[str] = None, headless: bool = False, timeout: int = 45) -> Tuple[Dict[str, str], str]:
    target_url = url or get_target(require=True)
    solver = BrowserBypass(headless=headless, timeout=timeout)
    cookies, ua, _ = uc.loop().run_until_complete(solver.solve(target_url))
    solver.save_session(cookies, ua)
    return cookies, ua


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bypass Cloudflare Turnstile & Managed Challenge via Native Browser Engine.")
    parser.add_argument("url", nargs="?", default=None, help="Target URL (default: TARGET_URL dari .env)")
    parser.add_argument("--headless", action="store_true", help="Jalankan browser dalam mode headless")
    parser.add_argument("--timeout", type=int, default=45, help="Batas waktu maksimum dalam detik (default: 45)")

    args = parser.parse_args()
    target_url = args.url or get_target(require=True)

    try:
        bypass(url=target_url, headless=args.headless, timeout=args.timeout)
        print("\n[+] Selesai. Anda sekarang dapat menjalankan 'python test_cookie.py' untuk memverifikasi.")
    except Exception as e:
        print(f"\n[-] Terjadi kesalahan: {e}")
        sys.exit(1)

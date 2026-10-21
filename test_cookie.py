#!/usr/bin/env python3
"""
Test Verifikasi Cloudflare Bypass.
Menguji apakah cookie dan User-Agent yang tersimpan di sessions/cf_session.json
dapat digunakan langsung untuk mengakses target tanpa memicu challenge Cloudflare.
"""
import sys
import requests
from config import TARGET, SESSION_FILE, COOKIE_FILE, SESSIONS_DIR, get_target
from flaresolverr_helper import FlareSolverrClient


def test_bypass(target_url: str):
    if not SESSION_FILE.exists():
        print(f"[-] File session '{SESSION_FILE}' tidak ditemukan.")
        print(f"[-] Pastikan file '{SESSION_FILE.name}' ada di dalam folder: {SESSIONS_DIR}")
        print("[-] Jalankan 'python flaresolverr_helper.py <URL>' terlebih dahulu untuk membuat session.")
        sys.exit(1)

    print("=" * 60)
    print(f"[*] Menguji akses target : {target_url}")
    print(f"[*] Menggunakan session  : {SESSION_FILE}")
    print("=" * 60)

    try:
        # Gunakan session helper yang otomatis memuat Cookie & User-Agent dari sessions/
        session = FlareSolverrClient.get_requests_session(SESSION_FILE)
    except Exception as e:
        print(f"[-] Gagal memuat session: {e}")
        sys.exit(1)

    print(f"[*] User-Agent : {session.headers.get('User-Agent')}")
    print(f"[*] Cookies    : {list(session.cookies.get_dict().keys())}")

    try:
        response = session.get(target_url, timeout=30, allow_redirects=False)
        
        status = response.status_code
        text = response.text
        
        # Indikator challenge Cloudflare
        is_cf_challenge = (
            "Just a moment..." in text
            or "challenge-platform" in text
            or "_cf_chl_opt" in text
            or (status in (403, 503) and "cloudflare" in text.lower())
        )

        print(f"\n[+] HTTP Status   : {status}")
        print(f"[+] Response Size : {len(text)} bytes")
        print(f"[+] CF Challenge  : {'TERDETEKSI (GAGAL)' if is_cf_challenge else 'TIDAK ADA (LOLOS)'}")

        if not is_cf_challenge and status in (200, 301, 302, 307, 308, 401, 403):
            print("\n[SUCCESS] Cloudflare Berhasil Dilewati! Cookie & User-Agent VALID.")
        else:
            print("\n[FAILED] Session kedaluwarsa atau User-Agent tidak cocok.")
            print("         Silakan jalankan ulang: python flaresolverr_helper.py <URL>")

    except requests.exceptions.RequestException as e:
        print(f"[-] Gagal mengirim request: {e}")
        sys.exit(1)


if __name__ == "__main__":
    target = get_target(require=True)
    test_bypass(target)

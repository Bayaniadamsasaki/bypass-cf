# Force Cloudflare

Toolkit Python sederhana untuk melewati tantangan bot/Turnstile **Cloudflare** menggunakan **FlareSolverr**. Toolkit ini mengambil token `cf_clearance` dan User-Agent yang sesuai, menyimpannya ke dalam folder `sessions/`, serta menyediakan interface Python `requests.Session` yang siap digunakan untuk request berikutnya.

---

## 🚀 Prasyarat

1. **Python 3.8+**
2. **FlareSolverr Service** (berjalan via Docker atau binary di port `8191`):
   ```bash
   docker run -d --name=flaresolverr -p 8191:8191 -e LOG_LEVEL=info ghcr.io/flaresolverr/flaresolverr:latest
   ```

---

## 📦 Instalasi

1. Install dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```

2. Salin template konfigurasi:
   ```bash
   cp .env.example .env
   ```
   Lalu sesuaikan `TARGET_URL` dan `FLARESOLVERR_URL` di dalam file `.env`.

---

## 📁 Struktur Direktori

```text
force-cloudflare/
├── sessions/                     # Folder penyimpanan session & cookies
│   ├── .gitkeep
│   ├── cf_cookies.example.txt    # Contoh format header cookies TXT
│   ├── cf_session.example.json   # Contoh format User-Agent & cookies JSON
│   ├── cf_cookies.txt            # (Auto-generated saat dijalankan)
│   └── cf_session.json           # (Auto-generated saat dijalankan)
├── .env.example                  # Template konfigurasi target & flaresolverr
├── .gitignore                    # Mengabaikan session rahasia & .env
├── config.py                     # Konfigurasi path & env
├── flaresolverr_helper.py        # Core bypass client (menyimpan output ke sessions/)
├── test_cookie.py                # Verifikasi bypass menggunakan session dari sessions/
├── requirements.txt              # Dependensi proyek
└── README.md                     # Dokumentasi
```

---

## 🛠️ Cara Penggunaan

### 1. Bypass Cloudflare & Simpan Session
Jalankan helper untuk memecahkan challenge Cloudflare pada target:
```bash
# Menggunakan TARGET_URL dari file .env
python flaresolverr_helper.py

# Atau tentukan target langsung via argumen CLI:
python flaresolverr_helper.py https://example.com
```
Skrip akan secara otomatis membuat/memperbarui file di dalam folder `sessions/`:
* `sessions/cf_session.json`: Berisi cookies + User-Agent browser yang sesuai.
* `sessions/cf_cookies.txt`: Header string cookies (format `k=v; k2=v2`) siap pakai untuk cURL/Postman.

---

### 2. Verifikasi Bypass
Uji apakah session yang tersimpan di `sessions/` dapat mengakses target tanpa terhalang challenge:
```bash
python test_cookie.py
# Atau:
python test_cookie.py https://example.com
```

---

### 3. Menggunakan Session di Skrip Python Anda
Anda dapat mengimpor `FlareSolverrClient` ke skrip Python lain:

```python
from flaresolverr_helper import FlareSolverrClient

# Dapatkan requests.Session yang otomatis memuat User-Agent & Cookies dari sessions/
session = FlareSolverrClient.get_requests_session()

# Request seperti biasa, Cloudflare akan menganggap Anda browser asli
response = session.get("https://example.com/api/data")
print(response.status_code, response.text[:200])
```

---

## 🔒 Keamanan
Semua file session asli di dalam folder `sessions/` (`cf_session.json`, `cf_cookies.txt`) serta `.env` sudah diabaikan oleh `.gitignore` sehingga aman dari kebocoran ke Git repository.

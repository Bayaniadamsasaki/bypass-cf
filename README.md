<div align="center">

# 🛡️ cf-bypass
### *Bypass Cloudflare Challenges & Manage Sessions Effortlessly*

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Cloudflare](https://img.shields.io/badge/Cloudflare-Turnstile%20Bypass-F38020?style=for-the-badge&logo=cloudflare&logoColor=white)](https://www.cloudflare.com/)
[![FlareSolverr](https://img.shields.io/badge/FlareSolverr-Integrated-orange?style=for-the-badge)](https://github.com/FlareSolverr/FlareSolverr)
[![Docker](https://img.shields.io/badge/Docker-Supported-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

<p align="center">
  <b>Toolkit Python untuk melewati verifikasi bot & Turnstile Cloudflare menggunakan FlareSolverr.</b><br>
  Otomatis mengekstrak token <code>cf_clearance</code>, menyelaraskan User-Agent, dan menghasilkan <code>requests.Session</code> yang siap pakai.
</p>

[🚀 Prasyarat](#-prasyarat) • [📦 Instalasi](#-instalasi) • [📁 Struktur](#-struktur-direktori) • [🛠️ Penggunaan](#️-cara-penggunaan)

</div>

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
cf-bypass/
├── sessions/                     # Folder penyimpanan session & cookies
│   ├── .gitkeep
│   ├── cf_cookies.example.txt    # Contoh format header cookies TXT
│   ├── cf_session.example.json   # Contoh format User-Agent & cookies JSON
│   ├── cf_cookies.txt            # (Auto-generated saat dijalankan)
│   └── cf_session.json           # (Auto-generated saat dijalankan)
├── .env.example                  # Template konfigurasi target & flaresolverr
├── .gitignore                    # Mengabaikan session rahasia & .env
├── config.py                     # Konfigurasi path & env
├── browser_bypass.py             # Bypass Turnstile / Managed Challenge via Native Browser Engine (Nodriver)
├── flaresolverr_helper.py        # Core bypass client via FlareSolverr (menyimpan output ke sessions/)
├── test_cookie.py                # Verifikasi bypass menggunakan session dari sessions/
├── requirements.txt              # Dependensi proyek
└── README.md                     # Dokumentasi
```

---

## 🛠️ Cara Penggunaan

### 1. Bypass Cloudflare & Simpan Session

Tersedia dua metode bypass:

#### **Opsi A: Native Browser Bypass (Rekomendasi Utama — Super Cepat ~4 detik)**
Metode ini menggunakan engine CDP bawaan (`nodriver`) langsung pada browser Chrome tanpa terdeteksi bot flag oleh Cloudflare Turnstile:
```bash
# Menggunakan TARGET_URL dari file .env
python browser_bypass.py

# Atau tentukan URL secara langsung:
python browser_bypass.py https://lms.universitasbumigora.ac.id/
```

#### **Opsi B: FlareSolverr Service**
Jika Anda menjalankan FlareSolverr service/container:
```bash
python flaresolverr_helper.py
# Atau:
python flaresolverr_helper.py https://example.com
```

Kedua opsi di atas otomatis mengekstrak dan menyimpan data sesi ke folder `sessions/`:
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


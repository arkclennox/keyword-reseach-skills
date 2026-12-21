# Google Keyword Planner MCP Server (Lokal & Gratis)

MCP server lokal berbasis Python yang menghubungkan AI agent langsung ke **Google Ads API (`KeywordPlanIdeaService`)** tanpa langganan pihak ketiga.

## Tool yang Tersedia
- `list_accessible_customers` — Cek daftar Customer ID Google Ads yang bisa diakses.
- `search_geo_targets` — Cari ID lokasi Google Ads (mis. Jakarta, Indonesia, US).
- `get_google_autocomplete` — Gali saran long-tail & pertanyaan segar langsung dari Google Search Autocomplete (gratis, tanpa API key).
- `generate_keyword_ideas` — Cari ide keyword + volume pencarian + kompetisi + kisaran bid CPC dari seed keyword atau URL, lengkap dengan filter `min_monthly_searches`, `max_monthly_searches` (mis. `<= 250` untuk KGR), `max_competition_index`, `include_terms`, dan `exclude_terms`.
- `get_historical_metrics` — Ambil metrik historis, rincian bulanan, serta ringkasan tren otomatis (`direction`, `trend_3m_pct`, `yoy_pct`, `seasonality`, `peak_month`).

---

## Panduan Setup Step-by-Step

### Langkah 1: Siapkan Google Cloud Project & Aktifkan Google Ads API
1. Buka [Google Cloud Console](https://console.cloud.google.com/).
2. Buat project baru (mis. `keyword-planner-mcp`) atau pilih project yang sudah ada.
3. Masuk ke **APIs & Services > Library**, cari **Google Ads API**, lalu klik **Enable**.

### Langkah 2: Ajukan Basic Access (Wajib untuk Keyword Planner)
1. Buka halaman **Google Ads API Overview** di Google Cloud Console.
2. Secara default project baru hanya mendapat **Test Access** (dan **Explorer Access** tidak mencakup Keyword Planner).
3. Ajukan **Basic Access** dan pastikan pada bagian **Permissible Use**, izin untuk **`KeywordPlanIdeaService` / `KeywordPlanService`** diaktifkan.

### Langkah 3: Buat Kredensial OAuth 2.0
1. Di Google Cloud Console, buka **APIs & Services > OAuth consent screen** (atau **Google Auth Platform**):
   - Pilih tipe **External** (jika bukan akun Google Workspace).
   - Tambahkan email Google Ads Anda di bagian **Test users**.
2. Buka **APIs & Services > Credentials > Create Credentials > OAuth client ID**.
3. Pilih Application type: **Desktop app**.
4. Unduh file JSON-nya lalu simpan sebagai `client_secret.json` di folder ini.

### Langkah 4: Generate `refresh_token` & `google-ads.yaml`
Jalankan perintah berikut di terminal (browser akan terbuka untuk login Google):

```bash
cd /Users/myusufnur/.gemini/antigravity/scratch/google-keyword-planner-mcp
uv run auth_setup.py --client-secrets client_secret.json
```

Jika Anda memakai akun Manager (MCC), tambahkan flag `--login-customer-id 1234567890`.
File `google-ads.yaml` akan otomatis terbuat di folder proyek ini.

### Langkah 5: Daftarkan ke Antigravity (`~/.gemini/config/mcp_config.json`)
Tambahkan entri berikut ke `~/.gemini/config/mcp_config.json`:

```json
{
  "mcpServers": {
    "google-keyword-planner": {
      "command": "/Users/myusufnur/.local/bin/uv",
      "args": [
        "--directory",
        "/Users/myusufnur/.gemini/antigravity/scratch/google-keyword-planner-mcp",
        "run",
        "server.py"
      ],
      "env": {
        "GOOGLE_ADS_CUSTOMER_ID": "1234567890"
      }
    }
  }
}
```

> Ganti `1234567890` dengan Customer ID akun Google Ads Anda (10 digit tanpa tanda strip). Jika belum tahu, Anda bisa mengosongkannya dulu lalu panggil tool `list_accessible_customers`.

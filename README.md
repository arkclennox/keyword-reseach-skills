# Keyword Research Skills + Google Keyword Planner MCP (Gratis & Lintas-Agent)

Paket lengkap **MCP Server lokal + Agent Skill (`keyword-research`)** untuk riset keyword organik (SEO, blog, konten, dan affiliate) berbasis data asli **Google Keyword Planner (`KeywordPlanIdeaService`)** dan **Google Autocomplete** — **100% gratis tanpa langganan pihak ketiga**, dan kompatibel dengan berbagai AI coding agent (**Antigravity, Claude Code, Claude Desktop, Cursor, Codex, Gemini CLI, OpenCode**, dll.).

---

## Fitur Utama

### MCP Server (`server.py`)
- `generate_keyword_ideas` — Cari ide keyword + volume pencarian + kompetisi + kisaran bid CPC dari seed keyword atau URL kompetitor, lengkap dengan filter `min_monthly_searches`, `max_monthly_searches` (mis. `<= 250` untuk KGR), `max_competition_index`, `include_terms`, dan `exclude_terms`.
- `get_google_autocomplete` — Gali *long-tail keyword* & pertanyaan segar langsung dari Google Search Autocomplete (gratis, tanpa API key).
- `get_historical_metrics` — Ambil metrik historis, rincian bulanan, serta ringkasan tren otomatis (`direction`, `trend_3m_pct`, `yoy_pct`, `seasonality`, `peak_month`).
- `search_geo_targets` — Cari ID lokasi Google (`geo_target_ids`) untuk kota, provinsi, atau negara target.
- `list_accessible_customers` — Cek daftar Customer ID Google Ads yang terhubung.

### Agent Skill (`skills/keyword-research/SKILL.md`)
- Kombinasi **Google Keyword Planner + Google Autocomplete** untuk long-tail segar dengan volume valid.
- Analisis **Tren 12 Bulan & Musiman** otomatis (*Rising / Stable / Declining*, *Evergreen vs Seasonal*).
- **SERP Reality Check** (cek kekuatan kompetitor halaman 1 Google).
- **Keyword Golden Ratio (KGR)** lengkap dengan perhitungan batas aman `allintitle` (`floor(0.25 * volume)`) dan link cek 1-klik.
- Penyusunan **Content Cluster** (Pillar + Supporting Articles) bebas kanibalisasi.

---

## 1. Instalasi MCP Server

### Prasyarat
- Python 3.11+ dan [`uv`](https://docs.astral.sh/uv/)
- Akun Google Ads aktif + Google Cloud Project dengan **Google Ads API** aktif dan **Basic Access** disetujui (OAuth Brand Verification selesai).

### Setup Lokal
```bash
git clone https://github.com/arkclennox/keyword-reseach-skills.git
cd keyword-reseach-skills
uv sync
```

### Generate Kredensial OAuth (`google-ads.yaml`)
1. Di Google Cloud Console, buat **OAuth 2.0 Client ID** bertipe **Desktop app** lalu unduh file JSON-nya sebagai `client_secret.json` di root folder repo ini.
2. Jalankan helper OAuth:
   ```bash
   uv run auth_setup.py --client-secrets client_secret.json
   ```
   *(Tambahkan `--login-customer-id 1234567890` jika menggunakan akun Manager/MCC).*

---

## 2. Menghubungkan MCP Server ke Berbagai AI Agent

Ganti `/PATH/TO/keyword-reseach-skills` dengan path folder hasil clone Anda, `uv` dengan path binary `uv` (cek via `which uv`), dan `1234567890` dengan Customer ID Google Ads Anda (10 digit tanpa strip).

### Antigravity (`~/.gemini/config/mcp_config.json`) / Claude Desktop (`claude_desktop_config.json`) / Cursor (`.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "google-keyword-planner": {
      "command": "uv",
      "args": [
        "--directory",
        "/PATH/TO/keyword-reseach-skills",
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

### Claude Code (CLI)
```bash
claude mcp add google-keyword-planner \
  -e GOOGLE_ADS_CUSTOMER_ID=1234567890 \
  -- uv --directory /PATH/TO/keyword-reseach-skills run server.py
```

---

## 3. Memasang Skill `keyword-research` Secara Global (Untuk Agent Apa Pun)

Skill di folder [`skills/keyword-research/SKILL.md`](./skills/keyword-research/SKILL.md) mengikuti standar terbuka **Agent Skills**, sehingga bisa dipasang secara global di berbagai agent:

### Cara Cepat (Lintas-Agent via `npx skills`)
```bash
npx skills add arkclennox/keyword-reseach-skills -g
```

### Cara Manual (Salin ke Folder Global Agent Anda)
| Agent | Folder Skill Global |
| :--- | :--- |
| **Standar Lintas-Agent** (Codex, OpenCode, Antigravity, dll.) | `~/.agents/skills/keyword-research/SKILL.md` |
| **Claude Code** | `~/.claude/skills/keyword-research/SKILL.md` |
| **Antigravity** | `~/.gemini/config/skills/keyword-research/SKILL.md` |
| **Cursor** | `~/.cursor/skills/keyword-research/SKILL.md` |

Contoh perintah salin manual:
```bash
mkdir -p ~/.agents/skills/keyword-research
cp skills/keyword-research/SKILL.md ~/.agents/skills/keyword-research/SKILL.md
```

---

## Contoh Prompt
- *"Pakai skill keyword-research, carikan 15 kandidat KGR (volume 30–250/bln) untuk niche kopi rumahan di Indonesia lengkap dengan SERP check."*
- *"Riset keyword affiliate untuk kategori TWS 100 ribuan di Indonesia, gabungkan GKP + Google Autocomplete, lalu buatkan 1 Pillar + 4 Supporting Articles."*
- *"Ambil ide keyword dari URL kompetitor `https://contoh.com/artikel` dan saring yang kompetisinya rendah."*

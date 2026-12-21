---
name: keyword-research
description: >-
  Riset keyword organik untuk SEO, blog, konten, dan affiliate menggunakan data
  live dari MCP server `google-keyword-planner` (Google Ads API
  KeywordPlanIdeaService + Google Autocomplete), analisis tren otomatis, SERP
  Reality Check, dan prinsip Keyword Golden Ratio (KGR). Aktifkan skill ini saat
  user meminta riset keyword, cari ide keyword, cek volume pencarian, cek tingkat
  kompetisi atau nilai komersial (CPC), analisis keyword dari URL kompetitor,
  mencari quick-win/low-competition atau KGR, membuat content cluster/ide artikel
  SEO, atau cek tren musiman keyword.
---

# Keyword Research Skill (`google-keyword-planner` MCP)

Skill lintas-agent untuk riset keyword organik (SEO, blog, konten, dan affiliate) berbasis data nyata dari **Google Keyword Planner**, **Google Autocomplete**, analisis tren otomatis, **SERP Reality Check**, dan prinsip **Keyword Golden Ratio (KGR)**.

> **Prasyarat:** MCP server `google-keyword-planner` sudah terpasang dan terhubung ke client AI Anda (Antigravity, Claude Code, Cursor, Codex, Gemini CLI, atau MCP client lainnya).

---

## Tool MCP yang Digunakan (`google-keyword-planner`)

1. **`generate_keyword_ideas`** *(utama)*
   - Mencari ide keyword dari `keywords` (maks. 20 seed) dan/atau `page_url` (halaman kompetitor atau website sendiri).
   - Filter bawaan: `min_monthly_searches`, `max_monthly_searches` (gunakan `<= 250` untuk mode KGR), `max_competition_index` (0–100), `include_terms`, `exclude_terms`, `sort_by`, dan `limit`.
   - Otomatis menyertakan `trend_summary` (`direction`, `trend_3m_pct`, `yoy_pct`, `seasonality`, `peak_month`).
2. **`get_google_autocomplete`**
   - Menggali saran *long-tail keyword* dan pertanyaan segar langsung dari Google Search Autocomplete (`expand_questions=True`, opsional `expand_alphabet=True`).
   - Selalu lanjutkan dengan `get_historical_metrics` untuk mendapatkan volume pencarian dan trennya di Google Keyword Planner.
3. **`get_historical_metrics`**
   - Mengambil volume pencarian bulanan, kompetisi, nilai CPC, serta `trend_summary` otomatis (dan rincian 12 bulan bila `include_monthly_breakdown=True`) untuk daftar keyword spesifik (hingga 10.000 keyword).
4. **`search_geo_targets`** & **`list_accessible_customers`**
   - Mencari ID lokasi Google (`geo_target_ids`) untuk kota/provinsi/negara target dan mengecek Customer ID aktif.

---

## Referensi Cepat ID Bahasa & Lokasi

| Bahasa | `language_id` | Lokasi | `geo_target_ids` |
| :--- | :---: | :--- | :---: |
| Bahasa Indonesia | `"1025"` *(default)* | Indonesia | `["2360"]` *(default)* |
| English | `"1000"` | United States | `["2840"]` |
| Malay | `"1102"` | Malaysia | `["2458"]` |
| Japanese | `"1005"` | Singapore | `["2702"]` |
| — | — | Global (semua lokasi) | `[]` |

Untuk kota/provinsi spesifik (mis. Jakarta, Surabaya, Bali, Bandung), panggil `search_geo_targets` terlebih dahulu.

---

## Alur Kerja Riset Keyword Organik

### 1. Tentukan Target & Mode Riset
- Default lokasi/bahasa: **Indonesia (`2360`) & Bahasa Indonesia (`1025`)** untuk prompt bahasa Indonesia, atau **US (`2840`) & English (`1000`)** untuk prompt bahasa Inggris (kecuali user menyebut lokasi lain).
- Sesuaikan fokus dengan tujuan user:
  - **SEO Blog / Trafik Organik:** prioritaskan volume stabil/naik (`RISING`/`STABLE`), *long-tail*, dan halaman 1 yang masih bisa ditembus.
  - **Konten Affiliate / Review Produk:** prioritaskan *Commercial* & *Transactional* (`terbaik`, `review`, `harga`, `rekomendasi`, `vs`) — gunakan CPC semata sebagai **indikator nilai komersial** (makin tinggi CPC, biasanya makin tinggi minat beli).
  - **Mode KGR (Website Baru / Cepat Ranking):** cari keyword dengan volume pencarian **<= 250/bln** yang sedikit kompetitornya di judul halaman (lihat bagian KGR di bawah).

### 2. Gali & Saring Keyword (Kombinasi GKP + Autocomplete)
- **Dari topik/niche:** panggil `generate_keyword_ideas` (3–8 seed variatif; bisa dibagi 2–3 batch sudut topik agar cakupan ide luas) **dan** `get_google_autocomplete` untuk menangkap pertanyaan/long-tail segar yang sering terlewat di GKP.
- **Validasi hasil Autocomplete:** kirim daftar saran terbaik dari `get_google_autocomplete` ke `get_historical_metrics` agar mendapat angka volume dan `trend_summary`.
- **Dari kompetitor:** masukkan URL kompetitor ke `page_url` pada `generate_keyword_ideas`.
- **Perhatikan `trend_summary`:** prioritaskan keyword bertren `RISING` atau `STABLE` (*EVERGREEN*), dan beri catatan khusus jika `DECLINING` atau `SEASONAL` (cantumkan `peak_month`-nya).

### 3. Klasifikasi Search Intent & Anti-Kanibalisasi
Kelompokkan keyword berdasarkan **Search Intent**:
- **Informational:** belajar/solusi (*cara, apa itu, tips, manfaat, penyebab*).
- **Commercial:** membandingkan sebelum beli (*terbaik, rekomendasi, review, perbandingan, vs*).
- **Transactional:** siap beli/bertindak (*harga, jual, beli, promo, sewa, jasa*).
- **Navigational:** mencari merek/situs tertentu.

Gabungkan variasi keyword yang *intent* dan hasil SERP-nya identik ke dalam **1 artikel yang sama** untuk mencegah *keyword cannibalization*.

### 4. SERP Reality Check (Wajib untuk 3–5 Kandidat Terbaik)
Ingat: `competition_index` di Keyword Planner adalah kompetisi pengiklan, **bukan** kesulitan ranking organik.
- Gunakan tool pencarian web yang tersedia di agent Anda (mis. `WebSearch` / `search_web` / browser search) pada 3–5 kandidat keyword terbaik untuk mengecek siapa yang mengisi halaman 1 Google:
  - **Mudah (Easy Win):** banyak forum/UGC (Quora, Reddit, Kaskus, TikTok, Facebook), artikel lawas, atau judul yang tidak menjawab keyword secara langsung.
  - **Menengah:** blog niche/media menengah, tapi konten masih bisa dibuat jauh lebih lengkap/terbaru.
  - **Berat (Hard):** didominasi marketplace raksasa, brand resmi, atau situs otoritas tinggi/pemerintah yang membahas topik sama persis.

### 5. Prinsip Keyword Golden Ratio (KGR)
Gunakan saat user mencari keyword cepat tembus halaman 1 (terutama untuk blog/website baru):
- **Rumus:** `KGR = (Jumlah hasil allintitle:"keyword") / (Avg. Monthly Searches)`
- **Syarat volume:** idealnya **`avg_monthly_searches` antara 20–250** (filter cepat dengan `min_monthly_searches=20, max_monthly_searches=250`).
- **Interpretasi:**
  - **`KGR < 0,25`** -> **Gold / Sangat Bagus** (peluang besar cepat masuk halaman 1–2 setelah terindeks).
  - **`0,25 – 1,00`** -> **Cukup Bagus** (masih bisa bersaing dengan konten lebih kuat).
  - **`KGR > 1,00`** -> **Sulit** (sudah terlalu banyak halaman menargetkan judul tersebut).
- **Cara eksekusi yang jujur & akurat:**
  1. Hitung otomatis batas aman untuk setiap kandidat: **`Maks. allintitle (KGR < 0,25) = floor(0,25 * volume)`** (mis. volume 200 -> harus `< 50` hasil `allintitle`).
  2. Cek saturasi judul halaman 1 lewat tool pencarian web yang tersedia.
  3. **Jangan pernah mengarang angka `allintitle` eksak.** Jika jumlah exact count tidak tersedia dari hasil pencarian, sertakan tautan cek 1-klik `https://www.google.com/search?q=allintitle:"<keyword>"` di tabel agar user bisa langsung memverifikasi angka `allintitle`.

---

## Format Output

1. **Ringkasan Temuan (2–4 poin):** total ide ditemukan, peluang terbaik berdasarkan volume + tren + SERP, dan temuan KGR (bila relevan).
2. **Tabel Keyword Utama / Quick-Win:** kolom `Keyword | Volume/bln | Tren (12B / Pola) | Intent | SERP Reality Check | Nilai Komersial (CPC)`.
3. **Tabel Kandidat KGR (bila volume <= 250 dicari):** kolom `Keyword | Volume/bln | Maks. allintitle (<0,25) | Intent / CPC | Link Cek allintitle`.
4. **Rekomendasi Content Cluster / Ide Artikel:** susun menjadi **1 Pillar Page** + **3–5 Supporting Articles** (bebas kanibalisasi) lengkap dengan saran judul dan target keyword utama + turunannya.

---

## Aturan Ketat
- Jangan mengarang angka volume pencarian, CPC, tren, maupun jumlah `allintitle`—semua angka harus berasal langsung dari tool.
- Jika filter terlalu ketat sehingga hasil sedikit, longgarkan filter lalu beri tahu user penyesuaiannya.

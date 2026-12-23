---
name: keyword-research
description: >-
  Organic keyword research for SEO, blogs, content marketing, and affiliate
  sites using live data from the `google-keyword-planner` MCP server (Google
  Ads API KeywordPlanIdeaService + Google Autocomplete), automatic trend
  analysis, page-1 SERP reality checks, and low-competition title-saturation
  filtering. Activate whenever the user asks for keyword research, keyword
  ideas, search volume, CPC/commercial value, competitor URL keyword analysis,
  low-competition quick wins, seasonal trend checks, or SEO content clusters.
---

# Keyword Research Skill (`google-keyword-planner` MCP)

A cross-agent workflow for organic keyword research (SEO, blogs, content, and affiliate) backed by live data from **Google Keyword Planner**, **Google Autocomplete**, automatic trend analysis, and **SERP Reality Checks**.

> **Prerequisite:** The `google-keyword-planner` MCP server must be installed and connected to your AI client (Antigravity, Claude Code, Cursor, Codex, Gemini CLI, or any MCP-compatible agent).

---

## MCP Tools (`google-keyword-planner`)

1. **`generate_keyword_ideas`** *(primary)*
   - Discovers keyword ideas from `keywords` (up to 20 seeds) and/or `page_url` (competitor or own page).
   - Built-in filters: `min_monthly_searches`, `max_monthly_searches`, `max_competition_index` (0–100), `include_terms`, `exclude_terms`, `sort_by`, and `limit`.
   - Automatically includes `trend_summary` (`direction`, `trend_3m_pct`, `yoy_pct`, `yoy_3m_pct`, `seasonality`, `peak_month`).
2. **`get_google_autocomplete`**
   - Mines fresh long-tail queries and questions directly from Google Search Autocomplete (`expand_questions=True`, optional `expand_alphabet=True`). If `queries_checked` is lower than `queries_planned`, raise `max_results` to cover the remaining expansions.
   - Always follow up with `get_historical_metrics` to get real search volumes and trend summaries.
3. **`get_historical_metrics`**
   - Fetches monthly search volume, competition index, CPC range, and `trend_summary` (plus 12-month breakdowns when `include_monthly_breakdown=True`) for specific keyword lists (up to 10,000 keywords).
4. **`search_geo_targets`** & **`list_accessible_customers`**
   - Resolves Google location IDs (`geo_target_ids`) for cities, regions, or countries, and lists accessible Google Ads Customer IDs.

---

## Quick Reference: Language & Geo Target IDs

| Language | `language_id` | Location | `geo_target_ids` |
| :--- | :---: | :--- | :---: |
| Indonesian | `"1025"` *(default)* | Indonesia | `["2360"]` *(default)* |
| English | `"1000"` | United States | `["2840"]` |
| Malay | `"1102"` | Malaysia | `["2458"]` |
| Japanese | `"1005"` | Singapore | `["2702"]` |
| — | — | Global (all locations) | `[]` |

For specific cities or provinces, call `search_geo_targets` first.

---

## Organic Keyword Research Workflow

### 1. Define Target & Research Mode
- Match the user's language in your final response. Default location/language: **Indonesia (`2360`) / Indonesian (`1025`)** for Indonesian prompts, or **United States (`2840`) / English (`1000`)** for English prompts, unless specified otherwise.
- Align prioritization with the user's goal:
  - **SEO Blog / Organic Traffic:** prioritize `RISING` or `STABLE` (*EVERGREEN*) long-tail queries with weak page-1 competition.
  - **Affiliate / Product Reviews:** prioritize *Commercial* and *Transactional* intent (`best`, `review`, `price`, `vs`, `terbaik`, `rekomendasi`, `harga`). Treat CPC strictly as a **commercial-value signal** (higher CPC usually indicates stronger buyer intent), not an ad-buying recommendation.
  - **Fast-Ranking Mode (New / Low-Authority Sites):** prioritize low-volume long-tail keywords (`20–250` monthly searches) with minimal exact-title competition (see Step 5).

### 2. Mine & Filter Keywords (GKP + Autocomplete)
- **Topic/Niche:** call `generate_keyword_ideas` (3–8 varied seeds; split into 2–3 distinct angle batches when broad coverage is needed) **and** `get_google_autocomplete`. **Never skip Autocomplete:** Keyword Planner can omit even high-volume long-tails. When a promising pattern appears (e.g. `<topic> + <title>`), rerun Autocomplete on that pattern with `expand_alphabet=True`.
- **Validate Autocomplete:** pass the best suggestions from `get_google_autocomplete` into `get_historical_metrics` to get verified search volumes and `trend_summary`.
- **Competitor URL:** pass the URL of a **specific article**, not the homepage; a multi-topic homepage returns the site's other topics. If a URL returns 0 ideas, pass 1–3 keywords from that article's title together with `page_url`, and narrow with `include_terms`.
- **Relevance filter:** before ranking anything, drop ideas that belong to another meaning or topic (e.g. `kultivasi` also means farming), misspelling matches, and brand/navigational queries the site cannot serve. When a word is ambiguous, confirm its meaning on page 1 of Google.
- **Reading volumes:** volumes are rounded buckets. `0` or missing metrics mean *no data*, not proof that nobody searches; report it as "no data". For news-like queries, read the monthly breakdown, because the average hides a recent spike.
- **Evaluate `trend_summary`:** `direction` only compares the last 3 months with the 3 months before, so season alone can move it. Check it against `yoy_3m_pct` (same 3 months last year; fall back to `yoy_pct`):
  - Call a keyword **rising** only when `direction` is `RISING` and the yearly change is positive.
  - `RISING` with a negative yearly change is a **rebound inside a long-term decline**; say so.
  - When the yearly value is `null`, say the yearly trend is unknown.
  - Flag `DECLINING` or `SEASONAL` keywords along with their `peak_month`.

### 3. Search Intent Classification & Anti-Cannibalization
Classify relevant keywords by **Search Intent**:
- **Informational:** learning or problem-solving (*how to, what is, tips, why, cara, penyebab*).
- **Commercial:** comparing options before buying (*best, review, vs, comparison, terbaik, rekomendasi*).
- **Transactional:** ready to buy or act (*price, buy, discount, near me, harga, jual, promo*).
- **Navigational:** brand or specific website queries.

Group near-identical variations that share the same intent and SERP into **one single article** to prevent keyword cannibalization.

### 4. SERP Reality Check (Top 3–5 Candidates)
Remember: `competition_index` in Keyword Planner measures **advertiser competition**, not organic SEO difficulty.
- Use your agent's available web search tool (e.g., `WebSearch` / `search_web` / browser search) on the top 3–5 candidates to inspect page-1 results:
  - **Easy Win:** forums/UGC (Reddit, Quora, Kaskus, TikTok), outdated posts, or pages whose titles do not directly answer the query.
  - **Medium:** niche blogs or mid-tier media that can be beaten with fresher, deeper, better-structured content.
  - **Hard:** dominated by major marketplaces, official brands, or high-authority editorial sites directly targeting the exact query.

### 5. Internal Fast-Ranking Title-Saturation Filter (Silent Heuristic)
When identifying low-competition, fast-ranking long-tail opportunities (especially for newer websites), apply this internal heuristic:
- Filter candidates with **`avg_monthly_searches` between 20 and 250** (`min_monthly_searches=20, max_monthly_searches=250`).
- Internally evaluate title saturation using the ratio **`exact-title count / avg_monthly_searches`**:
  - `< 0.25` → **High Priority / Fast-Ranking**
  - `0.25 – 1.00` → **Moderate Opportunity**
  - `> 1.00` → **Saturated / Harder**
- Compute the safe upper limit for each candidate: **`Max Exact-Title Pages = floor(0.25 * avg_monthly_searches)`**.
- Get the exact-title count from a Google search for **`intitle:"<keyword>"`** (quotes included). **Do not use `allintitle:"<keyword>"`:** Google returns titles that lack the exact phrase, so the count is far too high.
- Read the returned titles before trusting the count. If they do not contain the exact phrase, treat the count as unavailable.
- **Never fabricate exact-title counts.** When no count is available, provide a 1-click verification link `https://www.google.com/search?q=intitle:"<keyword>"` (URL-encoded) so the user can check it.
- A low exact-title count does not make a keyword easy by itself. Page 1 from Step 4 decides: pages that answer the query under a slightly different title are still competitors.
- **IMPORTANT OUTPUT RULE:** Apply this ratio and threshold strictly as an internal scoring technique. **Do NOT mention the terms "KGR" or "Keyword Golden Ratio" anywhere in your user-facing output** (headings, prose, or table labels). Present these results cleanly as **"Fast-Ranking Long-Tail Candidates"** (or **"Kandidat Long-Tail Cepat Ranking"** in Indonesian) with a column such as **"Target Max Title Matches"** / **"Batas Aman Judul Sama"**.

---

## Output Format

1. **Executive Summary (2–4 bullets):** total ideas explored, standout opportunities by volume + trend + SERP weakness, and key fast-ranking finds.
2. **Primary & Quick-Win Keywords Table:** `Keyword | Monthly Volume | Trend (12M / Pattern) | Intent | SERP Check | Commercial Value (CPC)`.
3. **Fast-Ranking Long-Tail Candidates Table (when low-volume <= 250 targets are included):** `Keyword | Monthly Volume | Target Max Title Matches | Intent / CPC | Title Check Link`. *(Never label this section or column with "KGR" or "Keyword Golden Ratio".)*
4. **Actionable Content Cluster:** **1 Pillar Page** + **3–5 Supporting Articles** (cannibalization-free) with suggested titles and primary + secondary target keywords.

---

## Strict Rules
- Never fabricate search volume, CPC, trend percentages, or exact-title counts — every number must come directly from tool output.
- Never mention "KGR" or "Keyword Golden Ratio" in user-facing responses, even when using the `< 0.25` title-saturation heuristic internally.
- If filters return too few results, relax them and briefly note the adjustment.

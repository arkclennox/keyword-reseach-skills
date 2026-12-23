"""Local MCP Server untuk Google Ads Keyword Planner (KeywordPlanIdeaService)."""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path
from typing import Any

import requests
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from mcp.server.mcpserver import MCPServer

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = BASE_DIR / "google-ads.yaml"

mcp = MCPServer(
    "google-keyword-planner",
    instructions=(
        "Local MCP server for organic keyword research using the Google Ads API "
        "(KeywordPlanIdeaService) and Google Autocomplete. Use "
        "list_accessible_customers to verify Customer IDs, search_geo_targets "
        "to look up location IDs, get_google_autocomplete to mine fresh "
        "long-tail queries and questions, generate_keyword_ideas for filtered "
        "keyword discovery, and get_historical_metrics for search volumes, "
        "automatic trend analysis, and seasonality."
    ),
)


def _clean_customer_id(customer_id: str | None) -> str:
    raw = customer_id or os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "")
    cleaned = raw.replace("-", "").strip()
    if not cleaned:
        raise ValueError(
            "customer_id belum diisi. Berikan parameter customer_id atau set "
            "environment variable GOOGLE_ADS_CUSTOMER_ID (10 digit tanpa strip). "
            "Gunakan tool list_accessible_customers untuk melihat daftar akun Anda."
        )
    return cleaned


def _get_client() -> GoogleAdsClient:
    """Muat GoogleAdsClient dari env var atau file google-ads.yaml."""
    if os.environ.get("GOOGLE_ADS_CLIENT_ID") and os.environ.get("GOOGLE_ADS_REFRESH_TOKEN"):
        config: dict[str, Any] = {
            "developer_token": os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
            "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
            "client_secret": os.environ.get("GOOGLE_ADS_CLIENT_SECRET", ""),
            "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
            "use_proto_plus": True,
        }
        login_cid = os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "").replace("-", "").strip()
        if login_cid:
            config["login_customer_id"] = login_cid
        return GoogleAdsClient.load_from_dict(config)

    config_path = Path(
        os.environ.get("GOOGLE_ADS_CONFIG_PATH", str(DEFAULT_CONFIG_PATH))
    ).expanduser()
    if not config_path.exists():
        raise FileNotFoundError(
            f"File konfigurasi tidak ditemukan di {config_path}. "
            "Jalankan 'uv run auth_setup.py --client-secrets client_secret.json' "
            "atau set GOOGLE_ADS_CONFIG_PATH / env var OAuth Google Ads."
        )
    return GoogleAdsClient.load_from_storage(path=str(config_path))


def _micros_to_currency(micros: int | None) -> float | None:
    if not micros:
        return None
    return round(micros / 1_000_000, 4)


def _format_google_ads_error(exc: GoogleAdsException) -> dict[str, Any]:
    errors = []
    hint = None
    for err in exc.failure.errors:
        code_name = str(err.error_code)
        errors.append({"message": err.message, "error_code": code_name})
        if (
            "DEVELOPER_TOKEN_NOT_APPROVED" in code_name
            or "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION" in code_name
            or "not allowed" in err.message.lower()
        ):
            hint = (
                "Akses proyek Google Cloud Anda masih Test/Explorer Access. "
                "KeywordPlanIdeaService membutuhkan Basic Access atau Standard Access "
                "serta Brand Verification yang sudah disetujui."
            )
    result: dict[str, Any] = {
        "error": "GoogleAdsException",
        "request_id": exc.request_id,
        "details": errors,
    }
    if hint:
        result["hint"] = hint
    return result


def _set_history_range(client: GoogleAdsClient, request: Any, months_back: int = 17) -> None:
    """Minta riwayat lebih dari 12 bulan agar perbandingan tahunan bisa dihitung.

    Default API hanya mengembalikan 12 bulan, sehingga bulan yang sama tahun lalu
    tidak ikut. Rentang ini tidak mengubah avg_monthly_searches.
    """
    today = date.today()
    start_index = today.year * 12 + (today.month - 1) - months_back
    year_month_range = request.historical_metrics_options.year_month_range
    month_enum = client.enums.MonthOfYearEnum
    # MonthOfYearEnum: JANUARY = 2 ... DECEMBER = 13
    year_month_range.start.year = start_index // 12
    year_month_range.start.month = month_enum(start_index % 12 + 2)
    year_month_range.end.year = today.year
    year_month_range.end.month = month_enum(today.month + 1)


def _pct_change(current: float, previous: float) -> float | None:
    if previous <= 0:
        return None
    return round(((current - previous) / previous) * 100, 1)


def _compute_trend_summary(monthly: list[dict[str, Any]]) -> dict[str, Any]:
    """Hitung tren 3 bulan, YoY, bulan puncak, dan pola musiman dari data bulanan.

    yoy_pct membandingkan bulan terakhir dengan bulan yang sama tahun lalu (butuh 13 bulan).
    yoy_3m_pct membandingkan 3 bulan terakhir dengan 3 bulan yang sama tahun lalu (butuh 15 bulan).
    Bulan puncak dan pola musiman dihitung dari 12 bulan terakhir.
    """
    if not monthly:
        return {}
    volumes = [m["monthly_searches"] for m in monthly]
    total_months = len(volumes)
    last_12 = monthly[-12:]

    peak = max(last_12, key=lambda m: m["monthly_searches"])
    avg_vol = sum(m["monthly_searches"] for m in last_12) / len(last_12)

    trend_3m_pct = (
        _pct_change(sum(volumes[-3:]), sum(volumes[-6:-3])) if total_months >= 6 else None
    )
    yoy_pct = _pct_change(volumes[-1], volumes[-13]) if total_months >= 13 else None
    yoy_3m_pct = (
        _pct_change(sum(volumes[-3:]), sum(volumes[-15:-12])) if total_months >= 15 else None
    )

    if trend_3m_pct is not None and trend_3m_pct >= 15:
        direction = "RISING"
    elif trend_3m_pct is not None and trend_3m_pct <= -15:
        direction = "DECLINING"
    else:
        direction = "STABLE"

    seasonality = (
        "SEASONAL"
        if avg_vol > 0 and peak["monthly_searches"] >= avg_vol * 2.0
        else "EVERGREEN"
    )

    return {
        "direction": direction,
        "trend_3m_pct": trend_3m_pct,
        "yoy_pct": yoy_pct,
        "yoy_3m_pct": yoy_3m_pct,
        "seasonality": seasonality,
        "peak_month": f"{peak['year']}-{peak['month']}",
        "peak_searches": peak["monthly_searches"],
    }


def _extract_metrics(metrics: Any, include_monthly: bool = False) -> dict[str, Any]:
    if not metrics:
        return {}
    data: dict[str, Any] = {
        "avg_monthly_searches": int(metrics.avg_monthly_searches or 0),
        "competition": metrics.competition.name if metrics.competition else "UNSPECIFIED",
        "competition_index": int(metrics.competition_index or 0),
        "low_top_of_page_bid": _micros_to_currency(metrics.low_top_of_page_bid_micros),
        "high_top_of_page_bid": _micros_to_currency(metrics.high_top_of_page_bid_micros),
    }
    raw_monthly = getattr(metrics, "monthly_search_volumes", None)
    if raw_monthly:
        monthly_list = [
            {
                "year": int(m.year),
                "month": m.month.name,
                "monthly_searches": int(m.monthly_searches or 0),
            }
            for m in raw_monthly
        ]
        data["trend_summary"] = _compute_trend_summary(monthly_list)
        if include_monthly:
            data["monthly_search_volumes"] = monthly_list[-12:]
    return data


@mcp.tool()
def list_accessible_customers() -> dict[str, Any]:
    """Menampilkan daftar Google Ads Customer ID yang bisa diakses oleh akun OAuth Anda."""
    try:
        client = _get_client()
        customer_service = client.get_service("CustomerService")
        response = customer_service.list_accessible_customers()
        customer_ids = [
            res.split("/")[-1] for res in response.resource_names
        ]
        return {
            "count": len(customer_ids),
            "customer_ids": customer_ids,
        }
    except GoogleAdsException as exc:
        return _format_google_ads_error(exc)
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def search_geo_targets(
    location_names: list[str],
    locale: str = "id",
    country_code: str = "ID",
) -> dict[str, Any]:
    """Mencari Geo Target ID Google Ads berdasarkan nama kota/negara (mis. ['Jakarta', 'Indonesia']).

    Args:
        location_names: Daftar nama lokasi yang ingin dicari.
        locale: Bahasa hasil (default 'id').
        country_code: Filter kode negara ISO 2 huruf (default 'ID', kosongkan untuk global).
    """
    try:
        client = _get_client()
        geo_service = client.get_service("GeoTargetConstantService")
        request = client.get_type("SuggestGeoTargetConstantsRequest")
        request.locale = locale
        if country_code:
            request.country_code = country_code
        request.location_names.names.extend(location_names)

        response = geo_service.suggest_geo_target_constants(request=request)
        suggestions = []
        for s in response.geo_target_constant_suggestions:
            geo = s.geo_target_constant
            suggestions.append(
                {
                    "id": str(geo.id),
                    "resource_name": geo.resource_name,
                    "name": geo.name,
                    "canonical_name": geo.canonical_name,
                    "country_code": geo.country_code,
                    "target_type": geo.target_type,
                    "reach": int(s.reach or 0),
                }
            )
        return {"count": len(suggestions), "suggestions": suggestions}
    except GoogleAdsException as exc:
        return _format_google_ads_error(exc)
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_google_autocomplete(
    seed: str,
    lang: str = "id",
    country: str = "id",
    expand_questions: bool = True,
    expand_alphabet: bool = False,
    max_results: int = 50,
) -> dict[str, Any]:
    """Mengambil saran long-tail keyword dan pertanyaan segar langsung dari Google Search Autocomplete (gratis, tanpa API key).

    Cocok dikombinasikan dengan get_historical_metrics untuk mengecek volume pencariannya di Google Keyword Planner.

    Args:
        seed: Kata kunci dasar (mis. 'sepatu lari' atau 'kopi arabika').
        lang: Kode bahasa 2 huruf (default 'id', mis. 'en').
        country: Kode negara 2 huruf (default 'id', mis. 'us').
        expand_questions: Perluas dengan awalan pertanyaan & komersial (cara, apa, kenapa, terbaik, vs, harga / how, what, why, best, vs).
        expand_alphabet: Perluas dengan variasi huruf a-z setelah seed (lebih banyak long-tail, agak lebih lambat).
        max_results: Jumlah maksimum saran unik yang dikembalikan (default 50).
    """
    clean_seed = seed.strip()
    if not clean_seed:
        return {"error": "Parameter 'seed' tidak boleh kosong."}

    queries = [clean_seed]
    if expand_questions:
        if lang.lower().startswith("id"):
            prefixes = ["cara", "apa", "kenapa", "rekomendasi", "harga"]
            suffixes = ["terbaik", "vs", "untuk pemula", "murah"]
        else:
            prefixes = ["how to", "what is", "why", "best"]
            suffixes = ["vs", "for beginners", "review", "price"]
        queries.extend(f"{p} {clean_seed}" for p in prefixes)
        queries.extend(f"{clean_seed} {s}" for s in suffixes)

    if expand_alphabet:
        queries.extend(f"{clean_seed} {ch}" for ch in "abcdefghijklmnopqrstuvwxyz")

    endpoint = "https://suggestqueries.google.com/complete/search"
    headers = {"User-Agent": "Mozilla/5.0"}
    seen: set[str] = set()
    suggestions: list[str] = []
    queries_checked = 0

    try:
        for q in queries:
            if len(suggestions) >= max(1, max_results):
                break
            resp = requests.get(
                endpoint,
                params={"client": "firefox", "hl": lang, "gl": country, "q": q},
                headers=headers,
                timeout=8,
            )
            resp.raise_for_status()
            queries_checked += 1
            payload = resp.json()
            if isinstance(payload, list) and len(payload) > 1 and isinstance(payload[1], list):
                for item in payload[1]:
                    text = str(item).strip()
                    key = text.lower()
                    if text and key not in seen:
                        seen.add(key)
                        suggestions.append(text)
                        if len(suggestions) >= max(1, max_results):
                            break
        return {
            "seed": clean_seed,
            "lang": lang,
            "country": country,
            "queries_checked": queries_checked,
            "queries_planned": len(queries),
            "count": len(suggestions),
            "suggestions": suggestions,
        }
    except Exception as exc:
        # Jangan buang saran yang sudah terkumpul bila satu permintaan gagal.
        return {
            "error": str(exc),
            "seed": clean_seed,
            "queries_checked": queries_checked,
            "queries_planned": len(queries),
            "count": len(suggestions),
            "suggestions": suggestions,
        }


@mcp.tool()
def generate_keyword_ideas(
    keywords: list[str] | None = None,
    page_url: str | None = None,
    customer_id: str | None = None,
    language_id: str = "1025",
    geo_target_ids: list[str] | None = None,
    include_adult_keywords: bool = False,
    include_monthly_breakdown: bool = False,
    min_monthly_searches: int | None = None,
    max_monthly_searches: int | None = None,
    max_competition_index: int | None = None,
    include_terms: list[str] | None = None,
    exclude_terms: list[str] | None = None,
    limit: int = 50,
    sort_by: str = "avg_monthly_searches",
) -> dict[str, Any]:
    """Menghasilkan ide keyword dari Google Keyword Planner berdasarkan seed keyword dan/atau URL.

    Args:
        keywords: Daftar seed keyword (maksimal 20 per permintaan).
        page_url: Opsional URL halaman website sebagai seed.
        customer_id: Customer ID Google Ads (10 digit tanpa strip). Jika kosong, memakai GOOGLE_ADS_CUSTOMER_ID.
        language_id: ID bahasa Google Ads (default '1025' = Bahasa Indonesia, '1000' = English).
        geo_target_ids: Daftar ID lokasi (default ['2360'] = Indonesia; '2840' = United States).
        include_adult_keywords: Sertakan keyword dewasa (default False).
        include_monthly_breakdown: Sertakan rincian volume per bulan (default False).
        min_monthly_searches: Filter minimum rata-rata pencarian bulanan (opsional).
        max_monthly_searches: Filter maksimum rata-rata pencarian bulanan (opsional, mis. 250 untuk low-volume fast-ranking long-tail).
        max_competition_index: Filter maksimum indeks kompetisi 0-100 (opsional, mis. 40 untuk low competition).
        include_terms: Hanya tampilkan keyword yang mengandung salah satu kata/frasa ini (case-insensitive).
        exclude_terms: Buang keyword yang mengandung salah satu kata/frasa ini (case-insensitive).
        limit: Jumlah maksimum hasil yang dikembalikan (default 50).
        sort_by: Urutkan berdasarkan 'avg_monthly_searches', 'competition_index', 'low_top_of_page_bid', atau 'high_top_of_page_bid'.
    """
    if not keywords and not page_url:
        return {"error": "Minimal salah satu dari 'keywords' atau 'page_url' harus diisi."}
    if keywords and len(keywords) > 20:
        return {"error": "Maksimal 20 seed keywords per panggilan generate_keyword_ideas."}

    try:
        cid = _clean_customer_id(customer_id)
        client = _get_client()
        service = client.get_service("KeywordPlanIdeaService")

        request = client.get_type("GenerateKeywordIdeasRequest")
        request.customer_id = cid
        request.language = f"languageConstants/{language_id}"
        request.include_adult_keywords = include_adult_keywords
        request.keyword_plan_network = (
            client.enums.KeywordPlanNetworkEnum.GOOGLE_SEARCH
        )

        _set_history_range(client, request)

        targets = geo_target_ids if geo_target_ids is not None else ["2360"]
        for geo_id in targets:
            clean_geo = str(geo_id).replace("geoTargetConstants/", "").strip()
            if clean_geo:
                request.geo_target_constants.append(f"geoTargetConstants/{clean_geo}")

        if keywords and page_url:
            request.keyword_and_url_seed.url = page_url
            request.keyword_and_url_seed.keywords.extend(keywords)
        elif keywords:
            request.keyword_seed.keywords.extend(keywords)
        elif page_url:
            request.url_seed.url = page_url

        response = service.generate_keyword_ideas(request=request)

        inc_lower = [t.lower().strip() for t in (include_terms or []) if t.strip()]
        exc_lower = [t.lower().strip() for t in (exclude_terms or []) if t.strip()]

        total_before_filter = 0
        ideas: list[dict[str, Any]] = []
        for idea in response:
            total_before_filter += 1
            item = {"keyword": idea.text}
            item.update(_extract_metrics(idea.keyword_idea_metrics, include_monthly_breakdown))

            kw_lower = idea.text.lower()
            if min_monthly_searches is not None and item.get("avg_monthly_searches", 0) < min_monthly_searches:
                continue
            if max_monthly_searches is not None and item.get("avg_monthly_searches", 0) > max_monthly_searches:
                continue
            if max_competition_index is not None and item.get("competition_index", 0) > max_competition_index:
                continue
            if inc_lower and not any(t in kw_lower for t in inc_lower):
                continue
            if exc_lower and any(t in kw_lower for t in exc_lower):
                continue

            ideas.append(item)

        valid_sorts = {
            "avg_monthly_searches",
            "competition_index",
            "low_top_of_page_bid",
            "high_top_of_page_bid",
        }
        sort_key = sort_by if sort_by in valid_sorts else "avg_monthly_searches"
        ideas.sort(key=lambda x: x.get(sort_key) or 0, reverse=True)

        return {
            "customer_id": cid,
            "language_id": language_id,
            "geo_target_ids": targets,
            "total_before_filter": total_before_filter,
            "total_returned": len(ideas),
            "ideas": ideas[: max(1, limit)],
        }
    except GoogleAdsException as exc:
        return _format_google_ads_error(exc)
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def get_historical_metrics(
    keywords: list[str],
    customer_id: str | None = None,
    language_id: str = "1025",
    geo_target_ids: list[str] | None = None,
    include_monthly_breakdown: bool = True,
) -> dict[str, Any]:
    """Mengambil metrik volume pencarian historis, kompetisi, dan kisaran bid untuk daftar keyword spesifik.

    Args:
        keywords: Daftar keyword yang ingin dicek metrik historisnya (maks 10.000).
        customer_id: Customer ID Google Ads (10 digit tanpa strip).
        language_id: ID bahasa Google Ads (default '1025' = Bahasa Indonesia, '1000' = English).
        geo_target_ids: Daftar ID lokasi (default ['2360'] = Indonesia).
        include_monthly_breakdown: Sertakan rincian tren per bulan (default True).
    """
    if not keywords:
        return {"error": "Parameter 'keywords' tidak boleh kosong."}

    try:
        cid = _clean_customer_id(customer_id)
        client = _get_client()
        service = client.get_service("KeywordPlanIdeaService")

        request = client.get_type("GenerateKeywordHistoricalMetricsRequest")
        request.customer_id = cid
        request.keywords.extend(keywords)
        request.language = f"languageConstants/{language_id}"
        request.keyword_plan_network = (
            client.enums.KeywordPlanNetworkEnum.GOOGLE_SEARCH
        )

        _set_history_range(client, request)

        targets = geo_target_ids if geo_target_ids is not None else ["2360"]
        for geo_id in targets:
            clean_geo = str(geo_id).replace("geoTargetConstants/", "").strip()
            if clean_geo:
                request.geo_target_constants.append(f"geoTargetConstants/{clean_geo}")

        response = service.generate_keyword_historical_metrics(request=request)

        results: list[dict[str, Any]] = []
        for res in response.results:
            item: dict[str, Any] = {
                "keyword": res.text,
                "close_variants": list(res.close_variants),
            }
            item.update(_extract_metrics(res.keyword_metrics, include_monthly_breakdown))
            results.append(item)

        return {
            "customer_id": cid,
            "language_id": language_id,
            "geo_target_ids": targets,
            "count": len(results),
            "results": results,
        }
    except GoogleAdsException as exc:
        return _format_google_ads_error(exc)
    except Exception as exc:
        return {"error": str(exc)}


if __name__ == "__main__":
    mcp.run()

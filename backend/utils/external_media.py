import os
from typing import Any, Dict, List

import requests

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")
TMDB_REGION = os.getenv("TMDB_REGION", "US")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
OMDB_BASE_URL = "http://www.omdbapi.com/"


def find_tmdb_match(title: str, year: int | None = None) -> Dict[str, Any] | None:
    if not TMDB_API_KEY:
        return None

    params = {
        "api_key": TMDB_API_KEY,
        "query": title,
        "include_adult": False,
    }
    if year:
        params["year"] = year

    try:
        response = requests.get(f"{TMDB_BASE_URL}/search/movie", params=params, timeout=15)
        response.raise_for_status()
        results = response.json().get("results") or []
        return results[0] if results else None
    except Exception:
        return None


def get_tmdb_watch_providers(tmdb_id: int | str) -> List[Dict[str, str]]:
    if not TMDB_API_KEY or not tmdb_id:
        return []

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{tmdb_id}/watch/providers",
            params={"api_key": TMDB_API_KEY},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json() or {}
        region_data = (data.get("results") or {}).get(TMDB_REGION) or (data.get("results") or {}).get("US") or {}

        providers: List[Dict[str, str]] = []
        seen = set()

        for provider_type in ["flatrate", "rent", "buy"]:
            for item in region_data.get(provider_type, []) or []:
                name = item.get("provider_name")
                if not name or name in seen:
                    continue
                seen.add(name)
                providers.append({
                    "name": name,
                    "type": provider_type,
                    "logo_path": item.get("logo_path") or "",
                })

        return providers
    except Exception:
        return []


def fetch_omdb_ratings(title: str, year: int | None = None) -> List[Dict[str, str]]:
    if not OMDB_API_KEY:
        return []

    try:
        params = {"apikey": OMDB_API_KEY, "t": title}
        if year:
            params["y"] = str(year)

        response = requests.get(OMDB_BASE_URL, params=params, timeout=15)
        if response.status_code != 200:
            return []

        data = response.json() or {}
        ratings = data.get("Ratings") or []
        return [
            {"source": entry.get("Source"), "value": entry.get("Value")}
            for entry in ratings
            if entry.get("Source") and entry.get("Value")
        ]
    except Exception:
        return []


def get_media_external_data(media) -> Dict[str, Any]:
    tmdb_id = media.external_id
    if not tmdb_id:
        tmdb_match = find_tmdb_match(media.title, media.release_year)
        tmdb_id = tmdb_match.get("id") if tmdb_match else None

    providers = get_tmdb_watch_providers(tmdb_id) if tmdb_id else []
    ratings = fetch_omdb_ratings(media.title, media.release_year)

    return {
        "media_id": media.id,
        "title": media.title,
        "tmdb_id": tmdb_id,
        "ratings": ratings,
        "providers": providers,
    }

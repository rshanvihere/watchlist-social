import json
import os
import re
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


def normalize_award_name(name: str) -> str:
    if not name:
        return "Award"
    text = name.strip().lower()
    mapping = {
        "oscar": "Oscar",
        "golden globe": "Golden Globe",
        "golden globes": "Golden Globe",
        "bafta": "BAFTA",
        "emmy": "Emmy",
        "cannes": "Cannes",
        "grammy": "Grammy",
        "screen actors guild": "Screen Actors Guild",
        "sag": "Screen Actors Guild",
        "saturn": "Saturn",
        "critics choice": "Critics Choice",
        "palme d'or": "Palme d'Or",
        "tiff": "TIFF",
    }
    for key, value in mapping.items():
        if key in text:
            return value
    return name.strip().title()


def parse_awards(awards_text: str) -> List[Dict[str, Any]]:
    if not awards_text:
        return []

    entries: List[Dict[str, Any]] = []
    clauses = [c.strip() for c in re.split(r"\.\s*|\n+", awards_text) if c.strip()]

    for clause in clauses:
        if not clause:
            continue

        lc = clause.lower()
        if not any(keyword in lc for keyword in ["won", "nominated", "wins", "nominations", "award", "oscars", "globes", "bafta", "emmy", "cannes"]):
            continue

        year_match = re.search(r"\b(19|20)\d{2}\b", clause)
        year = year_match.group(0) if year_match else None

        # Example: Won 4 Oscars
        match = re.search(r"won\s+(\d+)\s+(.+?)(?:\s*$)", clause, re.I)
        if match:
            count, award_name = match.groups()
            entries.append({
                "award": normalize_award_name(award_name),
                "result": "won",
                "count": int(count),
                "year": year,
                "raw": clause,
            })
            continue

        # Example: Nominated for 2 Oscars
        match = re.search(r"nominated\s+for\s+(\d+)\s+(.+?)(?:\s*$)", clause, re.I)
        if match:
            count, award_name = match.groups()
            entries.append({
                "award": normalize_award_name(award_name),
                "result": "nominated",
                "count": int(count),
                "year": year,
                "raw": clause,
            })
            continue

        # Example: Another 152 wins & 204 nominations
        match = re.search(r"another\s+(\d+)\s+wins?\s*&\s*(\d+)\s+nominations?", clause, re.I)
        if match:
            wins, nominations = match.groups()
            entries.append({
                "award": "Various",
                "result": "wins_and_nominations",
                "count": {
                    "wins": int(wins),
                    "nominations": int(nominations),
                },
                "year": year,
                "raw": clause,
            })
            continue

        # Example: 4 wins & 1 nomination
        match = re.search(r"(\d+)\s+wins?\s*&\s*(\d+)\s+nominations?", clause, re.I)
        if match:
            wins, nominations = match.groups()
            entries.append({
                "award": "Various",
                "result": "wins_and_nominations",
                "count": {
                    "wins": int(wins),
                    "nominations": int(nominations),
                },
                "year": year,
                "raw": clause,
            })
            continue

        # Fallback for unstructured data
        entries.append({
            "award": "Award",
            "result": "unknown",
            "count": None,
            "year": year,
            "raw": clause,
        })

    return entries


def fetch_omdb_data(title: str, year: int | None = None) -> Dict[str, Any]:
    if not OMDB_API_KEY:
        return {"ratings": [], "awards_raw": None, "awards_parsed": []}

    try:
        params = {"apikey": OMDB_API_KEY, "t": title}
        if year:
            params["y"] = str(year)

        response = requests.get(OMDB_BASE_URL, params=params, timeout=15)
        if response.status_code != 200:
            return {"ratings": [], "awards_raw": None, "awards_parsed": []}

        data = response.json() or {}
        ratings = [
            {"source": entry.get("Source"), "value": entry.get("Value")}
            for entry in (data.get("Ratings") or [])
            if entry.get("Source") and entry.get("Value")
        ]
        awards_raw = data.get("Awards")
        awards_parsed = parse_awards(awards_raw) if awards_raw else []

        return {
            "ratings": ratings,
            "awards_raw": awards_raw,
            "awards_parsed": awards_parsed,
            "imdb_rating": data.get("imdbRating"),
            "imdb_votes": data.get("imdbVotes"),
        }
    except Exception:
        return {"ratings": [], "awards_raw": None, "awards_parsed": []}


def get_media_external_data(media) -> Dict[str, Any]:
    tmdb_id = media.external_id
    if not tmdb_id:
        tmdb_match = find_tmdb_match(media.title, media.release_year)
        tmdb_id = tmdb_match.get("id") if tmdb_match else None

    providers = get_tmdb_watch_providers(tmdb_id) if tmdb_id else []
    omdb_data = fetch_omdb_data(media.title, media.release_year)

    return {
        "media_id": media.id,
        "title": media.title,
        "tmdb_id": tmdb_id,
        "ratings": omdb_data.get("ratings", []),
        "providers": providers,
        "awards_raw": omdb_data.get("awards_raw"),
        "awards_parsed": omdb_data.get("awards_parsed", []),
    }

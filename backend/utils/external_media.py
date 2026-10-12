import json
import os
import re
from typing import Any, Dict, List
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")
TMDB_REGION = os.getenv("TMDB_REGION", "US")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
OMDB_BASE_URL = "http://www.omdbapi.com/"
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"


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

        if re.search(r"won\s+\d+\s+oscar|nominated\s+for\s+\d+\s+oscar|won\s+\d+\s+award|nominated\s+for\s+\d+\s+award", clause, re.I):
            entries.append({
                "award": "Award",
                "result": "unknown",
                "count": None,
                "year": year,
                "raw": clause,
            })
            continue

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
            "imdb_id": data.get("imdbID"),
        }
    except Exception:
        return {"ratings": [], "awards_raw": None, "awards_parsed": []}


def wikipedia_search_title(title: str, year: int | None = None) -> str | None:
    q = title.strip()
    if year:
        q = f"{q} {year}"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": q,
        "format": "json",
        "utf8": 1,
        "srlimit": 5,
    }
    try:
        response = requests.get(WIKIPEDIA_API, params=params, timeout=15)
        response.raise_for_status()
        results = response.json().get("query", {}).get("search", [])
        if not results:
            return None

        for item in results:
            snippet = item.get("snippet", "")
            if year and str(year) in item.get("title", ""):
                return item.get("title")
            if year and str(year) in snippet:
                return item.get("title")
        return results[0].get("title")
    except Exception:
        return None


def wikipedia_parse_awards_page(title: str) -> List[Dict[str, Any]]:
    if not title:
        return []

    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "titles": title,
        "format": "json",
        "redirects": 1,
    }
    try:
        response = requests.get(WIKIPEDIA_API, params=params, timeout=15)
        response.raise_for_status()
        pages = response.json().get("query", {}).get("pages", {})
        page = next(iter(pages.values()), {})
        content = page.get("extract", "")
        if not content:
            return []

        lines = content.splitlines()
        award_sections = []
        capture = False
        for line in lines:
            lower = line.lower()
            if re.search(r"award|accolade|nominations?", lower):
                if "awards" in lower or "accolades" in lower:
                    capture = True
                    award_sections.append(line)
                    continue
            if capture:
                award_sections.append(line)
                if len(award_sections) > 60:
                    break

        if not award_sections:
            return []

        detail_items: List[Dict[str, Any]] = []
        for line in award_sections:
            if not line.strip():
                continue
            if re.search(r"won|nominated|award|accolade|oscar|bafta|emmy|golden globe|cannes|festival", line, re.I):
                match = re.search(r"(Won|Nominated).*?(?:for|in)\s+(.+?)(?:\.|$)", line, re.I)
                if match:
                    result, category = match.groups()
                    detail_items.append({
                        "award_name": "Award",
                        "year": re.search(r"\b(19|20)\d{2}\b", line),
                        "category": category.strip() if category else None,
                        "result": "won" if result.lower() == "won" else "nominated",
                        "raw": line.strip(),
                    })
                    continue
                if re.search(r"(Academy|Golden Globe|BAFTA|Emmy|Cannes|Palme|Screen Actors Guild|Critics Choice)", line, re.I):
                    detail_items.append({
                        "award_name": re.search(r"(Academy|Golden Globe|BAFTA|Emmy|Cannes|Palme|Screen Actors Guild|Critics Choice)", line, re.I).group(0),
                        "year": re.search(r"\b(19|20)\d{2}\b", line).group(0) if re.search(r"\b(19|20)\d{2}\b", line) else None,
                        "category": None,
                        "result": "won" if "won" in line.lower() else "nominated" if "nominated" in line.lower() else "unknown",
                        "raw": line.strip(),
                    })

        return detail_items[:20]
    except Exception:
        return []


def get_imdb_awards_url(imdb_id: str | None) -> str | None:
    if not imdb_id:
        return None
    return f"https://www.imdb.com/title/{imdb_id}/awards"


def get_media_external_data(media) -> Dict[str, Any]:
    tmdb_id = media.external_id
    if not tmdb_id:
        tmdb_match = find_tmdb_match(media.title, media.release_year)
        tmdb_id = tmdb_match.get("id") if tmdb_match else None

    providers = get_tmdb_watch_providers(tmdb_id) if tmdb_id else []
    omdb_data = fetch_omdb_data(media.title, media.release_year)

    awards_raw = omdb_data.get("awards_raw")
    awards_parsed = omdb_data.get("awards_parsed", [])
    awards_detailed = []
    awards_source_url = None

    # Best-effort Wikipedia lookup for detailed award names/categories
    wiki_title = wikipedia_search_title(media.title, media.release_year)
    if wiki_title:
        awards_detailed = wikipedia_parse_awards_page(wiki_title)
        awards_source_url = f"https://en.wikipedia.org/wiki/{quote(wiki_title.replace(' ', '_'))}"

    imdb_id = omdb_data.get("imdb_id")
    imdb_awards_url = get_imdb_awards_url(imdb_id)

    return {
        "media_id": media.id,
        "title": media.title,
        "tmdb_id": tmdb_id,
        "ratings": omdb_data.get("ratings", []),
        "providers": providers,
        "awards_raw": awards_raw,
        "awards_parsed": awards_parsed,
        "awards_detailed": awards_detailed,
        "awards_source_url": awards_source_url,
        "imdb_awards_url": imdb_awards_url,
    }

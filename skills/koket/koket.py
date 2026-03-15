#!/usr/bin/env python3
"""
Köket.se recipe skill — search, fetch, and suggest recipes.

Usage:
    python koket.py --action search --query "pasta carbonara"
    python koket.py --action recipe --url "https://www.koket.se/slug"
    python koket.py --action suggest [--category vegetariskt]
"""

import argparse
import json
import sys
from urllib.parse import urlencode, quote

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError as e:
    print(json.dumps({"error": f"Missing dependency: {e}. Run: pip install requests beautifulsoup4"}))
    sys.exit(1)

BASE_URL = "https://www.koket.se"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/html, */*",
    "Accept-Language": "sv-SE,sv;q=0.9,en;q=0.8",
}
TIMEOUT = 15

CATEGORY_QUERIES = {
    "vegetariskt": "vegetariskt",
    "kyckling": "kyckling",
    "kött": "kött",
    "fisk": "fisk lax torsk",
    "pasta": "pasta",
    "snabb": "snabb vardagsmat",
    "dessert": "dessert kaka",
}


def search(query: str, limit: int = 10) -> dict:
    url = f"{BASE_URL}/api/search?{urlencode({'query': query})}"
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    items = data.get("items", [])
    results = [
        {
            "name": item.get("name", ""),
            "url": BASE_URL + item["url"] if item.get("url", "").startswith("/") else item.get("url", ""),
            "rating_count": item.get("rating_count", 0),
        }
        for item in items[:limit]
        if item.get("type") == "recipe" or item.get("url")
    ]
    return {"query": query, "results": results}


def get_recipe(url: str) -> dict:
    resp = requests.get(url, headers={**HEADERS, "Accept": "text/html"}, timeout=TIMEOUT)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    recipe_data = None

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            # Handle @graph arrays
            if isinstance(data, dict) and data.get("@graph"):
                for node in data["@graph"]:
                    if node.get("@type") == "Recipe":
                        recipe_data = node
                        break
            elif isinstance(data, dict) and data.get("@type") == "Recipe":
                recipe_data = data
            elif isinstance(data, list):
                for node in data:
                    if isinstance(node, dict) and node.get("@type") == "Recipe":
                        recipe_data = node
                        break
        except (json.JSONDecodeError, AttributeError):
            continue
        if recipe_data:
            break

    if not recipe_data:
        return {"error": f"Kunde inte hitta receptdata på {url}"}

    # Parse total time from ISO 8601 (e.g. PT30M, PT1H30M)
    total_time = recipe_data.get("totalTime", "")
    total_time_str = _parse_duration(total_time)

    # Rating
    rating_obj = recipe_data.get("aggregateRating", {})
    rating_str = ""
    if rating_obj:
        val = rating_obj.get("ratingValue", "")
        count = rating_obj.get("ratingCount", "")
        if val:
            rating_str = f"{val}/5" + (f" ({count} röster)" if count else "")

    # Author
    author = recipe_data.get("author", {})
    if isinstance(author, dict):
        author = author.get("name", "")
    elif isinstance(author, list):
        author = ", ".join(a.get("name", "") if isinstance(a, dict) else str(a) for a in author)

    # Instructions
    instructions = []
    for step in recipe_data.get("recipeInstructions", []):
        if isinstance(step, dict):
            text = step.get("text", step.get("name", ""))
        else:
            text = str(step)
        if text:
            instructions.append(text.strip())

    return {
        "name": recipe_data.get("name", ""),
        "author": author,
        "yield": recipe_data.get("recipeYield", ""),
        "total_time": total_time_str,
        "rating": rating_str,
        "ingredients": recipe_data.get("recipeIngredient", []),
        "instructions": instructions,
        "url": url,
    }


def suggest(category: str = "", limit: int = 5) -> dict:
    query = CATEGORY_QUERIES.get(category, category) if category else "populärt recept"
    url = f"{BASE_URL}/api/search?{urlencode({'query': query})}"
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    items = data.get("items", [])
    suggestions = [
        {
            "name": item.get("name", ""),
            "url": BASE_URL + item["url"] if item.get("url", "").startswith("/") else item.get("url", ""),
            "rating_count": item.get("rating_count", 0),
        }
        for item in items[:limit]
        if item.get("url")
    ]
    return {"category": category or "slumpmässigt", "suggestions": suggestions}


def _parse_duration(iso: str) -> str:
    """Convert ISO 8601 duration PT1H30M to '1 tim 30 min'."""
    if not iso:
        return ""
    import re
    hours = re.search(r"(\d+)H", iso)
    mins = re.search(r"(\d+)M", iso)
    parts = []
    if hours:
        parts.append(f"{hours.group(1)} tim")
    if mins:
        parts.append(f"{mins.group(1)} min")
    return " ".join(parts) if parts else iso


def main():
    parser = argparse.ArgumentParser(description="Köket.se recipe skill")
    parser.add_argument("--action", required=True, choices=["search", "recipe", "suggest"])
    parser.add_argument("--query", default="")
    parser.add_argument("--url", default="")
    parser.add_argument("--category", default="")
    args = parser.parse_args()

    try:
        if args.action == "search":
            if not args.query:
                result = {"error": "--query krävs för action=search"}
            else:
                result = search(args.query)
        elif args.action == "recipe":
            if not args.url:
                result = {"error": "--url krävs för action=recipe"}
            else:
                result = get_recipe(args.url)
        elif args.action == "suggest":
            result = suggest(args.category)
    except requests.exceptions.Timeout:
        result = {"error": "Timeout: koket.se svarade inte inom 15 sekunder"}
    except requests.exceptions.ConnectionError as e:
        result = {"error": f"Nätverksfel: {e}"}
    except requests.exceptions.HTTPError as e:
        result = {"error": f"HTTP-fel: {e}"}
    except Exception as e:
        result = {"error": str(e)}

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

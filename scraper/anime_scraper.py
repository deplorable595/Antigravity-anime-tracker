"""
Antigravity Anime Scraper
=========================
Fetches anime metadata from the Jikan (MyAnimeList) API and
POSTs it to the Spring Boot backend.

Usage:
    python anime_scraper.py
"""

import time
import json
import requests

# ── Configuration ──────────────────────────────────────────
JIKAN_BASE_URL = "https://api.jikan.moe/v4"
SPRING_BOOT_URL = "http://localhost:8080/api/anime/add"
RATE_LIMIT_SECONDS = 1  # Jikan allows ~3 req/sec; we play it safe


def search_anime(query: str) -> list[dict]:
    """Search for anime by title using the Jikan API."""
    url = f"{JIKAN_BASE_URL}/anime"
    params = {"q": query, "limit": 10}
    print(f"\n🔍 Searching Jikan for '{query}'...")

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    results = response.json().get("data", [])
    if not results:
        print("❌ No results found.")
    return results


def display_results(results: list[dict]) -> None:
    """Pretty-print search results for the user to pick from."""
    print(f"\n{'─' * 60}")
    print(f"{'#':<4} {'Title':<40} {'Episodes':<10} {'Score'}")
    print(f"{'─' * 60}")
    for i, anime in enumerate(results, start=1):
        title = anime.get("title", "N/A")[:38]
        episodes = anime.get("episodes") or "?"
        score = anime.get("score") or "N/A"
        print(f"{i:<4} {title:<40} {episodes:<10} {score}")
    print(f"{'─' * 60}")


def pick_anime(results: list[dict]) -> dict | None:
    """Let the user pick one anime from the search results."""
    while True:
        choice = input("\nEnter the number of the anime to add (or 'q' to cancel): ").strip()
        if choice.lower() == "q":
            return None
        try:
            index = int(choice) - 1
            if 0 <= index < len(results):
                return results[index]
            print("⚠️  Invalid number. Try again.")
        except ValueError:
            print("⚠️  Please enter a valid number.")


def build_payload(anime_data: dict) -> dict:
    """
    Transform Jikan API data into the JSON shape expected by
    the Spring Boot POST /api/anime/add endpoint.
    """
    # Extract the first studio name (if available)
    studios = anime_data.get("studios", [])
    studio_name = studios[0]["name"] if studios else "Unknown"

    # Extract image URL
    images = anime_data.get("images", {})
    image_url = images.get("jpg", {}).get("large_image_url") or images.get("jpg", {}).get("image_url")

    payload = {
        "title": anime_data.get("title", "Unknown"),
        "episodes": anime_data.get("episodes"),
        "malScore": anime_data.get("score"),
        "personalRating": None,
        "status": "Plan to Watch",
        "imageUrl": image_url,
        "studio": {
            "name": studio_name
        }
    }
    return payload


def post_to_backend(payload: dict) -> None:
    """POST the anime payload to the Spring Boot backend."""
    print(f"\n📡 Sending to Spring Boot at {SPRING_BOOT_URL}...")
    try:
        response = requests.post(
            SPRING_BOOT_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        if response.status_code == 201:
            saved = response.json()
            print(f"✅ Successfully added: {saved.get('title')} (ID: {saved.get('id')})")
        else:
            print(f"⚠️  Unexpected response [{response.status_code}]: {response.text}")
    except requests.ConnectionError:
        print("❌ Could not connect to the Spring Boot backend.")
        print("   Make sure the server is running on http://localhost:8080")
    except requests.RequestException as e:
        print(f"❌ Request failed: {e}")


def main():
    print("=" * 60)
    print("   🚀 Antigravity Anime Scraper")
    print("   Powered by Jikan (MyAnimeList) API")
    print("=" * 60)

    while True:
        query = input("\n🎬 Enter an anime title to search (or 'exit' to quit): ").strip()
        if query.lower() in ("exit", "quit", "q"):
            print("\n👋 Goodbye!")
            break
        if not query:
            print("⚠️  Please enter a title.")
            continue

        # 1. Search on Jikan
        try:
            results = search_anime(query)
        except requests.RequestException as e:
            print(f"❌ Jikan API error: {e}")
            continue

        if not results:
            continue

        # Rate-limit pause
        time.sleep(RATE_LIMIT_SECONDS)

        # 2. Show results & let user pick
        display_results(results)
        chosen = pick_anime(results)
        if chosen is None:
            print("↩️  Cancelled.")
            continue

        # 3. Build JSON payload
        payload = build_payload(chosen)
        print(f"\n📦 Payload preview:")
        print(json.dumps(payload, indent=2))

        # 4. Confirm and POST
        confirm = input("\n✅ Send this to the backend? (y/n): ").strip().lower()
        if confirm == "y":
            post_to_backend(payload)
        else:
            print("↩️  Skipped.")

        # Rate-limit pause before next search
        time.sleep(RATE_LIMIT_SECONDS)


if __name__ == "__main__":
    main()

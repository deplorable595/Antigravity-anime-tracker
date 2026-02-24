"""
Antigravity Bulk Anime Loader
==============================
Fetches top anime from the Jikan (MyAnimeList) API in bulk
and loads them into the Spring Boot backend.

Usage:
    python bulk_loader.py
"""

import time
import requests

# ── Configuration ──────────────────────────────────────────
JIKAN_BASE_URL = "https://api.jikan.moe/v4"
SPRING_BOOT_URL = "http://localhost:8080/api/anime/add"
PAGES_TO_FETCH = 8          # 25 anime per page = ~200 anime
RATE_LIMIT_SECONDS = 1.2    # Jikan rate limit: ~3 req/sec


def fetch_top_anime_page(page: int) -> list[dict]:
    """Fetch a single page of top anime from Jikan."""
    url = f"{JIKAN_BASE_URL}/top/anime"
    params = {"page": page, "limit": 25}
    
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    
    data = response.json()
    return data.get("data", [])


def post_anime(anime_data: dict) -> bool:
    """POST a single anime to the Spring Boot backend."""
    # Extract studio name
    studios = anime_data.get("studios", [])
    studio_name = studios[0]["name"] if studios else "Unknown"

    # Determine status from MAL airing status
    mal_status = anime_data.get("status", "")
    if mal_status == "Currently Airing":
        status = "Watching"
    elif mal_status == "Finished Airing":
        status = "Completed"
    else:
        status = "Plan to Watch"

    # Extract image URL
    images = anime_data.get("images", {})
    image_url = images.get("jpg", {}).get("large_image_url") or images.get("jpg", {}).get("image_url")

    payload = {
        "title": anime_data.get("title", "Unknown"),
        "episodes": anime_data.get("episodes"),
        "malScore": anime_data.get("score"),
        "personalRating": None,
        "status": status,
        "imageUrl": image_url,
        "studio": {
            "name": studio_name
        }
    }

    try:
        response = requests.post(
            SPRING_BOOT_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        return response.status_code == 201
    except requests.RequestException:
        return False


def main():
    print("=" * 60)
    print("  🚀 Antigravity Bulk Anime Loader")
    print("  Fetching top anime from MyAnimeList via Jikan API")
    print("=" * 60)

    all_anime = []

    # Step 1: Fetch anime from Jikan (top anime, multiple pages)
    for page in range(1, PAGES_TO_FETCH + 1):
        print(f"\n📥 Fetching page {page}/{PAGES_TO_FETCH} from Jikan...")
        try:
            anime_list = fetch_top_anime_page(page)
            all_anime.extend(anime_list)
            print(f"   ✅ Got {len(anime_list)} anime (total so far: {len(all_anime)})")
        except requests.RequestException as e:
            print(f"   ❌ Failed to fetch page {page}: {e}")

        # Respect Jikan rate limit
        if page < PAGES_TO_FETCH:
            time.sleep(RATE_LIMIT_SECONDS)

    print(f"\n{'─' * 60}")
    print(f"📦 Total anime fetched: {len(all_anime)}")
    print(f"{'─' * 60}")

    # Step 2: POST each anime to the Spring Boot backend
    print(f"\n📡 Posting anime to Spring Boot backend...")
    success_count = 0
    fail_count = 0

    for i, anime in enumerate(all_anime, start=1):
        title = anime.get("title", "Unknown")
        ok = post_anime(anime)
        if ok:
            success_count += 1
            status_icon = "✅"
        else:
            fail_count += 1
            status_icon = "⚠️"

        # Progress bar
        progress = int((i / len(all_anime)) * 40)
        bar = "█" * progress + "░" * (40 - progress)
        print(f"\r   [{bar}] {i}/{len(all_anime)} | {status_icon} {title[:40]}", end="", flush=True)

    print(f"\n\n{'═' * 60}")
    print(f"  🎉 DONE!")
    print(f"  ✅ Successfully added: {success_count}")
    if fail_count:
        print(f"  ⚠️  Failed: {fail_count}")
    print(f"  🌐 View at: http://localhost:8080")
    print(f"{'═' * 60}")


if __name__ == "__main__":
    main()

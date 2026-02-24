"""
Antigravity Live & Upcoming Anime Loader
==========================================
Fetches currently airing and upcoming anime from
the Jikan seasonal endpoints and loads them into
the Spring Boot backend.

Usage:
    python live_loader.py
"""

import time
import requests

# ── Configuration ──────────────────────────────────────────
JIKAN_BASE_URL = "https://api.jikan.moe/v4"
SPRING_BOOT_URL = "http://localhost:8080/api/anime/add"
RATE_LIMIT_SECONDS = 1.2


def fetch_seasonal(endpoint: str, pages: int = 3) -> list[dict]:
    """Fetch anime from a Jikan seasonal endpoint (multiple pages)."""
    all_anime = []
    for page in range(1, pages + 1):
        url = f"{JIKAN_BASE_URL}/{endpoint}"
        params = {"page": page, "limit": 25}
        print(f"   📥 Page {page}/{pages}...")

        try:
            response = requests.get(url, params=params, timeout=20)
            response.raise_for_status()
            data = response.json().get("data", [])
            all_anime.extend(data)
            print(f"      ✅ Got {len(data)} anime")
        except requests.RequestException as e:
            print(f"      ❌ Error: {e}")

        if page < pages:
            time.sleep(RATE_LIMIT_SECONDS)

    return all_anime


def post_anime(anime_data: dict, status: str) -> bool:
    """POST a single anime to the Spring Boot backend."""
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


def load_batch(anime_list: list[dict], status: str, label: str):
    """Post a batch of anime to the backend."""
    print(f"\n📡 Posting {len(anime_list)} {label} anime to backend...")
    success = 0
    for i, anime in enumerate(anime_list, 1):
        title = anime.get("title", "Unknown")
        if post_anime(anime, status):
            success += 1
            icon = "✅"
        else:
            icon = "⚠️"

        progress = int((i / len(anime_list)) * 40)
        bar = "█" * progress + "░" * (40 - progress)
        print(f"\r   [{bar}] {i}/{len(anime_list)} | {icon} {title[:35]}", end="", flush=True)

    print(f"\n   → {success}/{len(anime_list)} added successfully")
    return success


def main():
    print("=" * 60)
    print("  🔴 Antigravity Live & Upcoming Loader")
    print("  Fetching seasonal anime from Jikan API")
    print("=" * 60)

    # ── Fetch Currently Airing ──────────────────────────
    print(f"\n🔴 Fetching CURRENTLY AIRING anime...")
    airing = fetch_seasonal("seasons/now", pages=3)
    time.sleep(RATE_LIMIT_SECONDS)

    # ── Fetch Upcoming ──────────────────────────────────
    print(f"\n📅 Fetching UPCOMING anime...")
    upcoming = fetch_seasonal("seasons/upcoming", pages=3)

    print(f"\n{'─' * 60}")
    print(f"📦 Currently Airing: {len(airing)}")
    print(f"📦 Upcoming:         {len(upcoming)}")
    print(f"{'─' * 60}")

    # ── Post to Backend ─────────────────────────────────
    s1 = load_batch(airing, "Currently Airing", "Currently Airing")
    s2 = load_batch(upcoming, "Upcoming", "Upcoming")

    print(f"\n{'═' * 60}")
    print(f"  🎉 DONE!")
    print(f"  🔴 Currently Airing: {s1} loaded")
    print(f"  📅 Upcoming:         {s2} loaded")
    print(f"  🌐 View at: http://localhost:8080")
    print(f"{'═' * 60}")


if __name__ == "__main__":
    main()

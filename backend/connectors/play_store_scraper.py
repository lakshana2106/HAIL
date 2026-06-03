"""Play Store scraper stub for MarketMind Sentiment Agent.

Install: pip install google_play_scraper

This module provides a small helper to fetch reviews for a given Android app id
and normalize the fields we need: review text, rating, and date.
"""
from typing import List, Dict

try:
    from google_play_scraper import reviews, Sort
except Exception:  # pragma: no cover - optional dependency
    reviews = None
    Sort = None


def fetch_playstore_reviews(app_id: str, count: int = 200, lang: str = "en", country: str = "in") -> List[Dict]:
    """Fetch reviews for `app_id` (e.g. 'com.hdfcbank.app') using google_play_scraper.

    Returns a list of dicts with keys: 'review', 'rating', 'date', 'raw'.
    """
    if reviews is None:
        raise RuntimeError("google_play_scraper is not installed. Run: pip install google_play_scraper")

    result, _ = reviews(
        app_id,
        lang=lang,
        country=country,
        sort=Sort.NEWEST,
        count=count,
    )

    out = []
    for r in result:
        out.append({
            "review": r.get("content"),
            "rating": r.get("score"),
            "date": r.get("at"),
            "raw": r,
        })
    return out


if __name__ == "__main__":
    # quick manual test (replace app ids with real package names)
    sample_apps = {
        "HDFC": "com.hdfcbank.app",
        "ICICI": "com.axis.mobile",  # update to correct package
    }
    for name, pkg in sample_apps.items():
        try:
            rv = fetch_playstore_reviews(pkg, count=5)
            print(name, "->", len(rv), "reviews")
        except Exception as e:
            print(name, "error:", e)

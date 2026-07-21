"""
Command line runner for the Music Recommender Simulation.

This file runs the recommender against several distinct taste profiles so you
can compare how the rankings change as preferences change.

Core logic lives in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from typing import Dict, List

from src.recommender import load_songs, recommend_songs

# ---------------------------------------------------------------------------
# Taste profiles to stress-test the recommender (Phase 4).
# Each is a plain dict of preferences the scorer understands:
#   genre, mood, energy (0-1), and optional likes_acoustic (True/False).
# ---------------------------------------------------------------------------
PROFILES: List[Dict] = [
    {
        "name": "High-Energy Pop",
        "prefs": {"genre": "pop", "mood": "happy", "energy": 0.8, "likes_acoustic": False},
    },
    {
        "name": "Chill Lofi",
        "prefs": {"genre": "lofi", "mood": "chill", "energy": 0.35, "likes_acoustic": True},
    },
    {
        "name": "Deep Intense Rock",
        "prefs": {"genre": "rock", "mood": "intense", "energy": 0.9, "likes_acoustic": False},
    },
    # Adversarial / edge case: conflicting signals (high energy but sad/moody,
    # and no genre in the catalog). Tests whether the score degrades gracefully.
    {
        "name": "Conflicted (high energy + moody, unknown genre)",
        "prefs": {"genre": "metal", "mood": "moody", "energy": 0.95, "likes_acoustic": False},
    },
]


def print_recommendations(name: str, prefs: Dict, songs: List[Dict], k: int = 5) -> None:
    """Print the top-k recommendations for one profile in a readable layout."""
    recommendations = recommend_songs(prefs, songs, k=k)

    print("=" * 60)
    print(f"Profile: {name}")
    print(f"Preferences: {prefs}")
    print("=" * 60)
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"{rank}. {song['title']} by {song['artist']} - Score: {score:.2f}")
        print(f"   Because: {explanation}")
    print()


def main() -> None:
    songs = load_songs("data/songs.csv")

    for profile in PROFILES:
        print_recommendations(profile["name"], profile["prefs"], songs, k=5)


if __name__ == "__main__":
    main()

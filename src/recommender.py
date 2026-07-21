import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Scoring weights (the "Algorithm Recipe").
# These control how much each signal contributes to a song's score.
# Tuning these is the main "experiment" knob for the project.
# ---------------------------------------------------------------------------
GENRE_WEIGHT = 2.0      # exact match on favorite genre
MOOD_WEIGHT = 1.5       # exact match on favorite mood
ENERGY_WEIGHT = 2.0     # how close the song's energy is to the target
ACOUSTIC_WEIGHT = 1.0   # alignment with the user's acoustic preference


@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float


@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


# ---------------------------------------------------------------------------
# Shared scoring core
#
# Both the functional API (score_song / recommend_songs) and the OOP API
# (Recommender) funnel through _score(). Keeping one implementation means the
# two APIs can never drift apart.
# ---------------------------------------------------------------------------
def _score(prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score one song (as a dict) against a preferences dict.

    Returns (score, reasons) where reasons is a human-readable list explaining
    where the points came from. All preference keys are optional, so this works
    for the rich UserProfile as well as the small dict used in main.py.
    """
    score = 0.0
    reasons: List[str] = []

    # 1. Genre: a hard categorical match.
    if prefs.get("genre") and song.get("genre") == prefs["genre"]:
        score += GENRE_WEIGHT
        reasons.append(f"matches your favorite genre ({song['genre']})")

    # 2. Mood: a hard categorical match.
    if prefs.get("mood") and song.get("mood") == prefs["mood"]:
        score += MOOD_WEIGHT
        reasons.append(f"matches your {song['mood']} mood")

    # 3. Energy: a soft match. The closer the song's energy is to the target,
    #    the more points it earns (1.0 when identical, 0.0 when opposite).
    if prefs.get("energy") is not None and song.get("energy") is not None:
        closeness = 1.0 - abs(float(song["energy"]) - float(prefs["energy"]))
        score += ENERGY_WEIGHT * closeness
        if closeness >= 0.8:
            reasons.append("energy level is a close fit")
        elif closeness <= 0.4:
            reasons.append("energy level is quite different from what you want")

    # 4. Acoustic preference (only present on the OOP UserProfile path).
    if "likes_acoustic" in prefs and song.get("acousticness") is not None:
        acoustic = float(song["acousticness"])
        if prefs["likes_acoustic"]:
            score += ACOUSTIC_WEIGHT * acoustic
            if acoustic >= 0.6:
                reasons.append("has the acoustic sound you like")
        else:
            score += ACOUSTIC_WEIGHT * (1.0 - acoustic)
            if acoustic <= 0.4:
                reasons.append("leans electronic, as you prefer")

    if not reasons:
        reasons.append("no strong match, included to fill out the list")

    return score, reasons


def _song_to_dict(song: Song) -> Dict:
    """Convert a Song dataclass into the dict shape used by the scorer."""
    return {
        "id": song.id,
        "title": song.title,
        "artist": song.artist,
        "genre": song.genre,
        "mood": song.mood,
        "energy": song.energy,
        "tempo_bpm": song.tempo_bpm,
        "valence": song.valence,
        "danceability": song.danceability,
        "acousticness": song.acousticness,
    }


def _profile_to_prefs(user: UserProfile) -> Dict:
    """Convert a UserProfile dataclass into a preferences dict for the scorer."""
    return {
        "genre": user.favorite_genre,
        "mood": user.favorite_mood,
        "energy": user.target_energy,
        "likes_acoustic": user.likes_acoustic,
    }


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        prefs = _profile_to_prefs(user)
        # Score every song, then sort by score descending. We keep the Song
        # objects alongside their scores so we can return the objects.
        scored = [
            (song, _score(prefs, _song_to_dict(song))[0])
            for song in self.songs
        ]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return [song for song, _score_value in scored[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        prefs = _profile_to_prefs(user)
        score, reasons = _score(prefs, _song_to_dict(song))
        return (
            f"'{song.title}' by {song.artist} scored {score:.2f} because it "
            + ", ".join(reasons)
            + "."
        )


def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py

    Numeric columns are converted from strings to numbers so the scorer can do
    arithmetic on them.
    """
    numeric_float = {"energy", "valence", "danceability", "acousticness"}
    songs: List[Dict] = []

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            song = dict(row)
            song["id"] = int(song["id"])
            song["tempo_bpm"] = float(song["tempo_bpm"])
            for field in numeric_float:
                song[field] = float(song[field])
            songs.append(song)

    print(f"Loaded {len(songs)} songs from {csv_path}.")
    return songs


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against user preferences.
    Required by recommend_songs() and src/main.py

    Returns (score, reasons).
    """
    return _score(user_prefs, song)


def recommend_songs(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py

    Returns a list of (song_dict, score, explanation) tuples, sorted by score
    from highest to lowest, limited to the top k.
    """
    ranked: List[Tuple[Dict, float, str]] = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons)
        ranked.append((song, score, explanation))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return ranked[:k]

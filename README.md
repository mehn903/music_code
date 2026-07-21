# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

**My version — "VibeFinder":** a content-based recommender over a 10-song
catalog. It scores every song against a user's taste profile using four
signals — genre, mood, energy, and acoustic preference — adds up weighted
points, and returns the top matches. Every recommendation comes with a plain
language explanation of *why* it was chosen, so the system is never a black box.

---

## How The System Works

**How real platforms do it.** Big services like Spotify, TikTok, and YouTube
mostly blend two strategies. **Collaborative filtering** looks at *other users'
behavior* — likes, skips, replays, and playlist co-occurrence — and says "people
who listened to what you listen to also loved X," so it can surface songs that
share *no* obvious audio traits with your history. **Content-based filtering**
instead looks at the *song's own attributes* — genre, mood, tempo, energy,
"danceability" — and recommends tracks that are numerically similar to ones you
already like. Real systems combine both (a "hybrid" model) at massive scale,
which is how they handle brand-new songs (content-based has features even with no
listen history) and brand-new users (collaborative leans on the crowd). **My
version is purely content-based:** it has no other-user data, so it prioritizes
matching a single user's stated taste profile against each song's attributes and
ranks by how well they line up.

The system has three data pieces and one scoring rule.

- **`Song`** uses: `genre`, `mood`, `energy` (0–1), `tempo_bpm`, `valence`
  (0–1, "positivity"), `danceability` (0–1), and `acousticness` (0–1), plus
  `id`/`title`/`artist` for identity. The scorer currently uses **genre, mood,
  energy, and acousticness**; the other audio features are available for future
  experiments.
- **`UserProfile`** stores: `favorite_genre`, `favorite_mood`, `target_energy`
  (the energy level they're in the mood for), and `likes_acoustic` (a
  true/false preference for acoustic vs. electronic sound).
- **The `Recommender` computes a score** by adding up weighted points:

  | Signal | Rule | Weight |
  |--------|------|--------|
  | Genre | +full weight if the song's genre matches the favorite | 2.0 |
  | Mood | +full weight if the song's mood matches the favorite | 1.5 |
  | Energy | +`weight × (1 − distance)` — closer to `target_energy` scores higher | 2.0 |
  | Acoustic | rewards high `acousticness` if the user likes acoustic, otherwise rewards low | 1.0 |

  Genre and mood are **hard** (all-or-nothing) matches; energy and acoustic are
  **soft** (graded by how close the song is). The weights live in one place at
  the top of `recommender.py` so they're easy to tune.

- **Choosing what to recommend:** score every song, sort from highest to
  lowest, and return the top `k`.

Both a functional API (`load_songs` / `score_song` / `recommend_songs`, used by
`main.py`) and an object-oriented API (`Song` / `UserProfile` / `Recommender`,
used by the tests) share **one** scoring function, so they can never disagree.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Output from `python -m src.main` for the default **High-Energy Pop** profile
(`genre=pop, mood=happy, energy=0.8, likes_acoustic=False`):

```
============================================================
Profile: High-Energy Pop
Preferences: {'genre': 'pop', 'mood': 'happy', 'energy': 0.8, 'likes_acoustic': False}
============================================================
1. Sunrise City by Neon Echo - Score: 6.28
   Because: matches your favorite genre (pop); matches your happy mood; energy level is a close fit; leans electronic, as you prefer
2. Gym Hero by Max Pulse - Score: 4.69
   Because: matches your favorite genre (pop); energy level is a close fit; leans electronic, as you prefer
3. Rooftop Lights by Indigo Parade - Score: 4.07
   Because: matches your happy mood; energy level is a close fit; leans electronic, as you prefer
4. Storm Runner by Voltline - Score: 2.68
   Because: energy level is a close fit; leans electronic, as you prefer
5. Night Drive Loop by Neon Echo - Score: 2.68
   Because: energy level is a close fit; leans electronic, as you prefer
```

`main.py` runs three more profiles (Chill Lofi, Deep Intense Rock, and an
adversarial "Conflicted" profile) side by side — see
[the Evaluation section of the Model Card](model_card.md) for their full outputs
and a comparison of what changes between them.

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Experiments You Tried

- **Changing the genre weight (2.0 → 0.5):** the ranking became mood- and
  energy-driven. *Rooftop Lights* (happy, energetic, but only "indie pop")
  climbed above the pure pop tracks, because a genre match was no longer worth
  much. This shows how a single weight can reshape the entire top list.
- **Adding energy as a soft signal:** instead of treating energy as match / no
  match, scoring it by *distance* to `target_energy` let songs that are "almost
  right" still rank sensibly. It's why *Night Drive Loop* and *Storm Runner*
  round out the list even with no genre/mood match.
- **Different user types:** a `lofi / chill / low-energy / likes_acoustic` user
  gets the *Library Rain* / *Midnight Coding* / *Focus Flow* cluster, while the
  pop user above gets an almost disjoint set — the profile really does steer the
  output.

---

## Limitations and Risks

- It only works on a tiny 10-song catalog, so "top 5" is barely a filter.
- It does not understand lyrics, language, or vocals — only numeric audio tags.
- Genre and mood are exact-string matches, so "indie pop" never matches "pop"
  even though they're musically close.
- With genre weighted highest, the system can over-favor a user's stated
  favorite genre and rarely surface pleasant surprises (low serendipity).
- Tags come from the dataset as ground truth; any bias baked into how songs were
  labeled is inherited directly.

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Building this made concrete how a recommender "turns data into predictions": it
is really just a scoring rule with weights. There's no magic — every ranking
traces back to a few numbers and the relative importance I assigned them. Seeing
the same profile produce a completely different list once I nudged a single
weight was the clearest lesson: the system's "opinions" are the designer's
choices in disguise.

That's also where bias and unfairness can creep in. If a genre is
underrepresented in the catalog, or if the mood/genre labels were assigned
inconsistently, some users will systematically get worse recommendations through
no fault of their own. And because a heavy genre weight keeps recommending more
of what someone already likes, a system like this can quietly narrow a listener's
world instead of widening it — a filter-bubble effect that shows up in
real-world recommenders at massive scale.

# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Intended Use

VibeFinder generates a short, ranked list of song recommendations from a small
catalog, given a user's stated taste profile (favorite genre, favorite mood,
desired energy level, and whether they prefer an acoustic or electronic sound).

- **What it generates:** a top-`k` list of songs, each with a plain-language
  reason for why it was chosen.
- **Assumptions about the user:** that they can articulate their taste as a few
  simple preferences, and that those preferences are stable for the session.
- **Audience:** classroom exploration only. It is a teaching model for learning
  how content-based recommenders work — not a production system for real
  listeners.

---

## 3. How the Model Works

Imagine giving every song a report-card grade for one specific person. VibeFinder
looks at four things: does the song's genre match what you like? Does its mood
match? Is its energy close to the level you're in the mood for? And does its
acoustic-vs-electronic feel match your preference? Each of those earns points,
and some things count more than others — genre and energy matter most, a
mood match a bit less, and the acoustic feel is a tie-breaker.

- **Song features used:** genre, mood, energy, and acousticness (tempo, valence,
  and danceability are recorded but not yet scored).
- **User preferences considered:** favorite genre, favorite mood, target energy,
  and a like/dislike toggle for acoustic sound.
- **Turning that into a score:** add up the points from all four checks; the
  song with the most points is recommended first.
- **Changes from the starter logic:** the starter simply returned the first `k`
  songs with no scoring. I added a real weighted scoring rule, made energy and
  acoustic *graded* (how close?) rather than all-or-nothing, generated a written
  explanation for each pick, and routed both the functional and object-oriented
  versions through one shared scoring function.

---

## 4. Data

- **Size:** 10 songs (`data/songs.csv`).
- **Genres represented:** pop, lofi, rock, ambient, jazz, synthwave, indie pop.
- **Moods represented:** happy, chill, intense, relaxed, moody, focused.
- **Added/removed data:** none — I used the provided catalog as-is.
- **What's missing:** everything cultural and lyrical. There's no language,
  vocals, era, or artist-similarity information, and whole genres (hip-hop,
  classical, metal, electronic subgenres, world music) are absent. Musical taste
  is far richer than four numbers.

---

## 5. Strengths

- **Works well for users with a clear, mainstream-of-the-catalog taste.** The
  `pop / happy / high-energy` profile cleanly surfaces *Sunrise City*, which
  matches on all three signals.
- **Captures the "energy dial" correctly.** Because energy is scored by
  distance, songs that are close in energy still rank reasonably even without a
  genre or mood match — the ordering degrades gracefully.
- **Explanations match intuition.** When it recommends a song "because it matches
  your favorite genre and your happy mood," that reasoning is transparent and
  checkable, which matched what I expected each pick to be.

---

## 6. Limitations and Bias

- **Features it ignores:** lyrics, language, vocals, tempo, valence,
  danceability, artist, and era.
- **Underrepresented categories:** with only 1–2 songs per genre/mood, any user
  whose taste falls outside the catalog's clusters gets weak results. Moods like
  "focused" appear once, so a focused user has almost nothing to choose from.
- **Overfitting to one preference:** genre carries the highest weight, so the
  system tends to pile up more of a user's favorite genre and rarely introduces
  variety — low serendipity.
- **Unfair-by-labeling:** exact-string matching means "indie pop" never counts
  as "pop," so users of near-miss genres are penalized purely by how songs were
  tagged, not by real musical distance.

---

## 7. Evaluation

### Profiles tested

I ran `python -m src.main`, which scores every song against four distinct
profiles:

1. **High-Energy Pop** — `pop / happy / energy 0.8 / electronic`
2. **Chill Lofi** — `lofi / chill / energy 0.35 / acoustic`
3. **Deep Intense Rock** — `rock / intense / energy 0.9 / electronic`
4. **Conflicted (adversarial)** — `metal / moody / energy 0.95 / electronic`
   (a genre not in the catalog, paired with a high energy but a moody vibe)

Top-5 output for each:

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

============================================================
Profile: Chill Lofi
Preferences: {'genre': 'lofi', 'mood': 'chill', 'energy': 0.35, 'likes_acoustic': True}
============================================================
1. Library Rain by Paper Lanterns - Score: 6.36
   Because: matches your favorite genre (lofi); matches your chill mood; energy level is a close fit; has the acoustic sound you like
2. Midnight Coding by LoRoom - Score: 6.07
   Because: matches your favorite genre (lofi); matches your chill mood; energy level is a close fit; has the acoustic sound you like
3. Focus Flow by LoRoom - Score: 4.68
   Because: matches your favorite genre (lofi); energy level is a close fit; has the acoustic sound you like
4. Spacewalk Thoughts by Orbit Bloom - Score: 4.28
   Because: matches your chill mood; energy level is a close fit; has the acoustic sound you like
5. Coffee Shop Stories by Slow Stereo - Score: 2.85
   Because: energy level is a close fit; has the acoustic sound you like

============================================================
Profile: Deep Intense Rock
Preferences: {'genre': 'rock', 'mood': 'intense', 'energy': 0.9, 'likes_acoustic': False}
============================================================
1. Storm Runner by Voltline - Score: 6.38
   Because: matches your favorite genre (rock); matches your intense mood; energy level is a close fit; leans electronic, as you prefer
2. Gym Hero by Max Pulse - Score: 4.39
   Because: matches your intense mood; energy level is a close fit; leans electronic, as you prefer
3. Sunrise City by Neon Echo - Score: 2.66
   Because: energy level is a close fit; leans electronic, as you prefer
4. Night Drive Loop by Neon Echo - Score: 2.48
   Because: energy level is a close fit; leans electronic, as you prefer
5. Rooftop Lights by Indigo Parade - Score: 2.37
   Because: energy level is a close fit; leans electronic, as you prefer

============================================================
Profile: Conflicted (high energy + moody, unknown genre)
Preferences: {'genre': 'metal', 'mood': 'moody', 'energy': 0.95, 'likes_acoustic': False}
============================================================
1. Night Drive Loop by Neon Echo - Score: 3.88
   Because: matches your moody mood; energy level is a close fit; leans electronic, as you prefer
2. Gym Hero by Max Pulse - Score: 2.91
   Because: energy level is a close fit; leans electronic, as you prefer
3. Storm Runner by Voltline - Score: 2.82
   Because: energy level is a close fit; leans electronic, as you prefer
4. Sunrise City by Neon Echo - Score: 2.56
   Because: energy level is a close fit; leans electronic, as you prefer
5. Rooftop Lights by Indigo Parade - Score: 2.27
   Because: energy level is a close fit; leans electronic, as you prefer
```

### Profile-to-profile comparisons

- **High-Energy Pop vs. Chill Lofi:** these are near opposites and the output
  proves it. The pop user gets the loud, electronic, happy cluster (*Sunrise
  City*, *Gym Hero*); the lofi user gets the quiet, acoustic, chill cluster
  (*Library Rain*, *Midnight Coding*). The two top-5 lists share **no** songs.
  This is the system working as intended: a lower `target_energy` plus
  `likes_acoustic=True` pulls the whole ranking toward calm, acoustic tracks.
- **High-Energy Pop vs. Deep Intense Rock:** both want high energy and an
  electronic feel, so the *bottom* of their lists overlaps (the same
  high-energy songs fill slots 3–5). The *top* differs because genre and mood
  flip the winner: *Sunrise City* leads for pop, but *Storm Runner* (the only
  "rock/intense" track) leaps to #1 for the rock user. Same energy target,
  different genre/mood → same tail, different head.
- **Deep Intense Rock vs. Conflicted:** the conflicted profile asks for a genre
  that doesn't exist (*metal*) and a moody vibe. With no genre match possible,
  its scores collapse (top score 3.88 vs. 6.38 for rock) and the list is driven
  almost entirely by energy, with a single mood point nudging *Night Drive
  Loop* to the top. This shows the graceful-degradation goal met, but also the
  weakness: when nothing matches well, the ranking is basically "whatever is
  loudest."

### Experiment run

- **Weight shift (genre 2.0 → 0.5):** dropping the genre weight let *Rooftop
  Lights* (indie pop) jump above *Gym Hero* (true pop) for the pop user — a
  one-line change reordered the results, showing how sensitive the system is to
  weights. The math stayed valid (scores just shifted down by the reduced genre
  contribution); the change made results *different*, not obviously *better*.

### Automated tests

The two tests in `tests/test_recommender.py` confirm the recommender returns the
right number of songs sorted by score and that explanations are non-empty. Both
pass (`pytest` → `2 passed`).

---

## 8. Future Work

- **Use more features:** fold in valence, danceability, and tempo so "vibe" is
  captured by more than four signals.
- **Fuzzy category matching:** treat "indie pop" as partially matching "pop"
  instead of a hard miss.
- **Better explanations:** show the point contribution of each signal, not just
  which ones fired.
- **Diversity in the top results:** add a penalty for recommending too many songs
  from the same genre/artist, so the list isn't a monoculture.
- **Richer user tastes:** allow multiple favorite genres/moods and weight them,
  rather than a single choice each.

---

## 9. Personal Reflection

The biggest thing I learned is that a recommender is just a scoring rule, and its
"taste" is really the designer's choices about which signals matter and by how
much. What surprised me was how fragile the rankings are: nudging one weight
completely reordered the recommendations, even though the songs and the user
never changed. That reframed how I think about the apps I use every day — when a
streaming service recommends something, I now picture a weighted score behind it,
and I'm more aware that those weights can quietly keep me inside a narrow slice of
what's out there.

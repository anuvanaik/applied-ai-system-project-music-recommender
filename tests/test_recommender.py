"""Automated tests for the score-based recommender (src/recommender.py).

Covers: scoring logic (genre/mood/energy/acoustic match), ranking order
and `k` limiting, CSV loading and type conversion, and the OOP
Recommender/Song/UserProfile API.
"""

import pytest

from src.recommender import (
    Recommender,
    Song,
    UserProfile,
    load_songs,
    recommend_songs,
    score_song,
)


@pytest.fixture
def sample_song_dicts():
    return [
        {
            "id": 1,
            "title": "Sunrise City",
            "artist": "Neon Echo",
            "genre": "pop",
            "mood": "happy",
            "energy": 0.82,
            "tempo_bpm": 118,
            "valence": 0.84,
            "danceability": 0.79,
            "acousticness": 0.18,
        },
        {
            "id": 2,
            "title": "Library Rain",
            "artist": "Paper Lanterns",
            "genre": "lofi",
            "mood": "chill",
            "energy": 0.35,
            "tempo_bpm": 72,
            "valence": 0.60,
            "danceability": 0.58,
            "acousticness": 0.86,
        },
        {
            "id": 3,
            "title": "Iron Cathedral",
            "artist": "Grimvane",
            "genre": "metal",
            "mood": "angry",
            "energy": 0.95,
            "tempo_bpm": 160,
            "valence": 0.30,
            "danceability": 0.52,
            "acousticness": 0.03,
        },
    ]


@pytest.fixture
def sample_songs(sample_song_dicts):
    return [Song(**d) for d in sample_song_dicts]


# ---- score_song (dict-based / functional API) ----

def test_score_song_full_match_scores_highest(sample_song_dicts):
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.82}
    score, reasons = score_song(user_prefs, sample_song_dicts[0])
    assert score > 9.0
    assert any("Genre match" in r for r in reasons)
    assert any("Mood match" in r for r in reasons)


def test_score_song_no_match_scores_low(sample_song_dicts):
    user_prefs = {"genre": "jazz", "mood": "relaxed", "energy": 0.0}
    score, _ = score_song(user_prefs, sample_song_dicts[2])  # Iron Cathedral, energy 0.95
    assert score < 1.0


def test_score_song_acoustic_bonus_applies_only_when_requested(sample_song_dicts):
    lofi_song = sample_song_dicts[1]  # acousticness 0.86
    prefs_no_acoustic = {"genre": "lofi", "mood": "chill", "energy": 0.35}
    prefs_acoustic = {"genre": "lofi", "mood": "chill", "energy": 0.35, "likes_acoustic": True}

    score_without, _ = score_song(prefs_no_acoustic, lofi_song)
    score_with, reasons_with = score_song(prefs_acoustic, lofi_song)

    assert score_with > score_without
    assert any("Acoustic match" in r for r in reasons_with)


# ---- recommend_songs (functional API) ----

def test_recommend_songs_ranks_best_match_first(sample_song_dicts):
    user_prefs = {"genre": "metal", "mood": "angry", "energy": 0.95}
    results = recommend_songs(user_prefs, sample_song_dicts, k=3)

    assert len(results) == 3
    top_song, top_score, _ = results[0]
    assert top_song["title"] == "Iron Cathedral"
    scores = [score for _, score, _ in results]
    assert scores == sorted(scores, reverse=True)


def test_recommend_songs_respects_k(sample_song_dicts):
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8}
    results = recommend_songs(user_prefs, sample_song_dicts, k=1)
    assert len(results) == 1


def test_recommend_songs_explanation_is_joined_reasons(sample_song_dicts):
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8}
    results = recommend_songs(user_prefs, sample_song_dicts, k=1)
    _, _, explanation = results[0]
    assert "Genre match" in explanation
    assert "; " in explanation or explanation.count(":") >= 1


# ---- load_songs ----

def test_load_songs_parses_types_correctly(tmp_path):
    csv_content = (
        "id,title,artist,genre,mood,energy,tempo_bpm,valence,danceability,acousticness\n"
        "1,Test Song,Test Artist,pop,happy,0.7,120,0.8,0.75,0.2\n"
    )
    csv_path = tmp_path / "songs.csv"
    csv_path.write_text(csv_content, encoding="utf-8")

    songs = load_songs(str(csv_path))

    assert len(songs) == 1
    song = songs[0]
    assert song["id"] == 1
    assert isinstance(song["id"], int)
    assert song["energy"] == 0.7
    assert isinstance(song["energy"], float)
    assert song["title"] == "Test Song"


# ---- Recommender / Song / UserProfile (OOP API) ----

def test_recommender_class_recommend_ranks_best_match_first(sample_songs):
    recommender = Recommender(sample_songs)
    user = UserProfile(
        favorite_genre="lofi",
        favorite_mood="chill",
        target_energy=0.35,
        likes_acoustic=True,
    )

    results = recommender.recommend(user, k=3)

    assert results[0].title == "Library Rain"


def test_recommender_class_explain_recommendation(sample_songs):
    recommender = Recommender(sample_songs)
    user = UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.82,
        likes_acoustic=False,
    )
    song = sample_songs[0]  # Sunrise City

    explanation = recommender.explain_recommendation(user, song)

    assert "Genre match: pop" in explanation
    assert "Mood match: happy" in explanation

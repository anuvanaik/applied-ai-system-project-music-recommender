"""Automated tests for the RAG pipeline (src/retrieval.py).

Covers: keyword retrieval and `k` limiting, context formatting, and
`answer_query`'s guardrails (empty query, overlong query, missing API
key) and success/failure paths. The Gemini client is mocked throughout,
so no real network calls or API key are required to run the suite.
"""

from unittest.mock import MagicMock, patch

import pytest

from src.retrieval import MAX_QUERY_LENGTH, answer_query, build_context, retrieve


@pytest.fixture
def sample_songs():
    return [
        {
            "id": 1,
            "title": "Sunrise City",
            "artist": "Neon Echo",
            "genre": "pop",
            "mood": "happy",
            "energy": 0.82,
        },
        {
            "id": 2,
            "title": "Library Rain",
            "artist": "Paper Lanterns",
            "genre": "lofi",
            "mood": "chill",
            "energy": 0.35,
        },
        {
            "id": 3,
            "title": "Iron Cathedral",
            "artist": "Grimvane",
            "genre": "metal",
            "mood": "angry",
            "energy": 0.95,
        },
    ]


# ---- retrieve() ----

def test_retrieve_matches_by_genre_keyword(sample_songs):
    results = retrieve("lofi", sample_songs)
    assert len(results) == 1
    assert results[0]["title"] == "Library Rain"


def test_retrieve_matches_by_mood_keyword(sample_songs):
    results = retrieve("chill", sample_songs)
    assert results[0]["title"] == "Library Rain"


def test_retrieve_matches_by_title_word(sample_songs):
    results = retrieve("cathedral", sample_songs)
    assert results[0]["title"] == "Iron Cathedral"


def test_retrieve_no_match_returns_empty(sample_songs):
    results = retrieve("xylophone jazz", sample_songs)
    assert results == []


def test_retrieve_respects_k(sample_songs):
    # Query words that match all three songs on some field
    results = retrieve("happy chill angry", sample_songs, k=2)
    assert len(results) == 2


# ---- build_context() ----

def test_build_context_formats_each_song(sample_songs):
    context = build_context(sample_songs[:2])
    assert "Sunrise City" in context
    assert "Neon Echo" in context
    assert "Library Rain" in context
    assert context.count("\n") == 1  # two songs -> one newline between them


def test_build_context_empty_list_returns_empty_string():
    assert build_context([]) == ""


# ---- answer_query() guardrails (no API call should be made) ----

def test_answer_query_rejects_empty_query(sample_songs):
    with patch("src.retrieval.genai.Client") as mock_client:
        result = answer_query("   ", sample_songs)

    assert "enter a question" in result.lower()
    mock_client.assert_not_called()


def test_answer_query_rejects_overlong_query(sample_songs, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    too_long = "a" * (MAX_QUERY_LENGTH + 1)

    with patch("src.retrieval.genai.Client") as mock_client:
        result = answer_query(too_long, sample_songs)

    assert "too long" in result.lower()
    mock_client.assert_not_called()


def test_answer_query_rejects_missing_api_key(sample_songs, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with patch("src.retrieval.genai.Client") as mock_client:
        result = answer_query("chill lofi song", sample_songs)

    assert "misconfiguration" in result.lower()
    mock_client.assert_not_called()


# ---- answer_query() success and failure paths (Gemini call mocked) ----

def test_answer_query_returns_generated_text(sample_songs, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")

    fake_response = MagicMock()
    fake_response.text = "Try 'Library Rain' by Paper Lanterns."
    fake_client_instance = MagicMock()
    fake_client_instance.models.generate_content.return_value = fake_response

    with patch("src.retrieval.genai.Client", return_value=fake_client_instance) as mock_client:
        result = answer_query("chill lofi song", sample_songs)

    mock_client.assert_called_once_with(api_key="fake-key")
    assert result == "Try 'Library Rain' by Paper Lanterns."


def test_answer_query_handles_api_exception_gracefully(sample_songs, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")

    fake_client_instance = MagicMock()
    fake_client_instance.models.generate_content.side_effect = RuntimeError("network down")

    with patch("src.retrieval.genai.Client", return_value=fake_client_instance):
        result = answer_query("chill lofi song", sample_songs)

    assert "went wrong" in result.lower()

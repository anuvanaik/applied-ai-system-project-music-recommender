"""
Simple RAG (Retrieval-Augmented Generation) system for the music recommender.

Retrieval: rank songs from data/songs.csv against the user's free-text query
using the existing keyword/attribute scoring logic.
Augmentation: format the top retrieved songs into a context block.
Generation: send the query + context to Gemini, which answers grounded only
in the retrieved songs.
"""

import logging
import os
from typing import Dict, List

from dotenv import load_dotenv
from google import genai

from src.recommender import load_songs

load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

MODEL = "gemini-flash-latest"
MAX_QUERY_LENGTH = 300


def retrieve(query: str, songs: List[Dict], k: int = 5) -> List[Dict]:
    """Retrieves the top-k songs most relevant to a free-text query.

    Scores each song by counting how many query words appear in its
    title/artist/genre/mood, plus a small bonus for genre/mood exact matches.
    """
    query_words = set(query.lower().split())

    def score(song: Dict) -> float:
        haystack = f"{song['title']} {song['artist']} {song['genre']} {song['mood']}".lower()
        matches = sum(1 for word in query_words if word in haystack)
        if song["genre"].lower() in query_words:
            matches += 2
        if song["mood"].lower() in query_words:
            matches += 2
        return matches

    scored = [(song, score(song)) for song in songs]
    scored = [pair for pair in scored if pair[1] > 0]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return [song for song, _ in scored[:k]]


def build_context(songs: List[Dict]) -> str:
    """Formats retrieved songs into a context block for the prompt."""
    lines = []
    for song in songs:
        lines.append(
            f"- \"{song['title']}\" by {song['artist']} "
            f"(genre: {song['genre']}, mood: {song['mood']}, energy: {song['energy']})"
        )
    return "\n".join(lines)


def answer_query(query: str, songs: List[Dict], k: int = 5) -> str:
    """Runs the full RAG pipeline: retrieve relevant songs, then ask Gemini
    to answer the query grounded in that context."""
    query = query.strip()

    if not query:
        logger.warning("Rejected empty query")
        return "Please enter a question or describe what kind of song you want."

    if len(query) > MAX_QUERY_LENGTH:
        logger.warning("Rejected query exceeding %d chars", MAX_QUERY_LENGTH)
        return f"Query is too long (max {MAX_QUERY_LENGTH} characters). Please shorten it."

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY is not set")
        return "Server misconfiguration: GEMINI_API_KEY is not set."

    logger.info("Query received: %r", query)

    retrieved = retrieve(query, songs, k=k)
    logger.info("Retrieved %d matching song(s)", len(retrieved))

    if not retrieved:
        context = "No matching songs were found in the catalog."
    else:
        context = build_context(retrieved)

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL,
            contents=(
                "You are a music recommendation assistant. Answer the user's "
                "question using only the songs listed in the provided catalog "
                "excerpt. If the excerpt doesn't contain a good match, say so "
                "instead of inventing songs.\n\n"
                f"Catalog excerpt:\n{context}\n\n"
                f"Question: {query}"
            ),
        )
    except Exception:
        logger.exception("Gemini API call failed")
        return "Sorry, something went wrong while generating a recommendation. Please try again."

    answer = response.text or ""
    logger.info("Response generated (%d chars)", len(answer))
    return answer


if __name__ == "__main__":
    import sys

    user_query = " ".join(sys.argv[1:]) or "I want something upbeat and happy"
    print(answer_query(user_query, load_songs("data/songs.csv")))

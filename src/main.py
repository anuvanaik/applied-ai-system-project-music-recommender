"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.recommender import load_songs, recommend_songs
from src.retrieval import answer_query


def main() -> None:
    songs = load_songs("data/songs.csv")

    # Starter example profile
    user_prefs = {"genre": "pop", "mood": "happy", "energy": 0.8}

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\nTop Recommendations")
    print("=" * 40)
    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"\n{rank}. {song['title']} (Score: {score:.2f}/10)")
        print("-" * 40)
        for reason in explanation.split("; "):
            print(f"  - {reason}")

    # RAG-based natural language query over the same catalog
    query = "I want something upbeat and happy"
    print("\n\nRAG Answer")
    print("=" * 40)
    print(f"Query: {query}\n")
    print(answer_query(query, songs))


if __name__ == "__main__":
    main()
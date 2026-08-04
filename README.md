# Applied AI System — Music Recommender

A simple music recommender with two pieces:

- **Score-based recommender** (`src/recommender.py`) — ranks songs from `data/songs.csv` by genre, mood, and energy match against a user profile.
- **RAG (Retrieval-Augmented Generation) system** (`src/retrieval.py`) — retrieves relevant songs by keyword match, then asks Gemini to answer a free-text question grounded only in those retrieved songs.

## BASE CODE: Ai110-module3show-musicrecommendersimulation-starter
The original base code only ranked song by genre, mood, and energy based on the user's profile, which you edited in main.py. The user couldn't ask questions to what songs to recommend.

## Architecture Overview

The users has two options ask for recommendations. The score-based recommender or the RAG. If the user uses the scorebased recommender they input their user profile, then the recommend_songs function ranks it by genre/mood/energy with some explanations giving user a ranking of top 5 songs based on their profile. For RAG, the user asks ai recommendation which Gemini generates an answer for them. For Gemini there guadrails to ensure the program doesn't share info with that is critical and shows a fallbak message. They both send data to console which the human will read.

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get a Gemini API key

Create a free API key at [ai.google.dev/gemini-api/docs/api-key](https://ai.google.dev/gemini-api/docs/api-key).

### 3. Add your API key

Create a file named `.env` in the project root (same folder as this README) with:

```
GEMINI_API_KEY=your-key-here
```

This file is gitignored and will never be committed. The scripts load it automatically via `python-dotenv`.

## Running it

Run the full demo (score-based recommendations + a sample RAG query):

```bash
python -m src.main
```

Ask the RAG system your own question:

```bash
python -m src.retrieval "give me a chill song for studying"
```

> Run these from the project's root folder, at a normal terminal prompt (not inside the Python `>>>` interactive prompt).

## Project structure

```
data/songs.csv       # song catalog
src/recommender.py   # score-based recommendation logic
src/retrieval.py     # RAG: retrieve + augment + generate (Gemini)
src/main.py          # CLI entry point, runs both pipelines
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'src'` | Run from the project root using `python -m src.main`, not `python src/main.py` from another folder |
| `ValueError: No API key was provided` | Make sure `.env` exists in the project root with a valid `GEMINI_API_KEY` |
| `SyntaxError: invalid syntax` on a `python -m ...` command | You're inside the Python `>>>` prompt — type `exit()` first, then run the command at your normal shell prompt |

## Sample Interactions

### Score-based recommender

**Command:**
```bash
python -m src.main
```

**Input** (hardcoded in `src/main.py`): `{"genre": "pop", "mood": "happy", "energy": 0.8}`

**Output:**
```
1. Sunrise City (Score: 9.96/10)
   - Genre match: pop
   - Mood match: happy
   - Energy similarity: 0.98 (song=0.82, target=0.8)
2. Coastal Highway (Score: 6.96/10)
   - Genre match: pop
   - Energy similarity: 0.98 (song=0.78, target=0.8)
3. Solar Flare (Score: 6.86/10)
   - Genre match: pop
   - Energy similarity: 0.93 (song=0.87, target=0.8)
```

**Input:** `{"genre": "lofi", "mood": "chill", "energy": 0.3}`

**Output:**
```
1. Cardigan Weather (Score: 9.96/10)
   - Genre match: lofi
   - Mood match: chill
   - Energy similarity: 0.98 (song=0.32, target=0.3)
2. Study Break Sunset (Score: 9.92/10)
   - Genre match: lofi
   - Mood match: chill
   - Energy similarity: 0.96 (song=0.34, target=0.3)
3. Library Rain (Score: 9.90/10)
   - Genre match: lofi
   - Mood match: chill
   - Energy similarity: 0.95 (song=0.35, target=0.3)
```

**Input:** `{"genre": "metal", "mood": "angry", "energy": 0.9}`

**Output:**
```
1. Iron Cathedral (Score: 9.90/10)
   - Genre match: metal
   - Mood match: angry
   - Energy similarity: 0.95 (song=0.95, target=0.9)
2. Broken Amps (Score: 9.86/10)
   - Genre match: metal
   - Mood match: angry
   - Energy similarity: 0.93 (song=0.97, target=0.9)
3. Crownless King (Score: 9.84/10)
   - Genre match: metal
   - Mood match: angry
   - Energy similarity: 0.92 (song=0.98, target=0.9)
```

### RAG (Gemini)

**Command:**
```bash
python -m src.retrieval "give me a chill song for studying"
```

**Input:** `"give me a chill song for studying"`

**Output:**
```
Here are a few chill songs from the catalog that would be great for studying:

* "Library Rain" by Paper Lanterns (Genre: lofi, Mood: chill, Energy: 0.35)
* "Cardigan Weather" by Paper Lanterns (Genre: lofi, Mood: chill, Energy: 0.32)
* "Spacewalk Thoughts" by Orbit Bloom (Genre: ambient, Mood: chill, Energy: 0.28)
* "Ocean Static" by Orbit Bloom (Genre: ambient, Mood: chill, Energy: 0.24)
```

**Input:** `"I want something upbeat and happy"`

**Output:**
```
Here are the best upbeat and happy recommendations from the catalog, ordered by energy level:

* "Sugar Rush" by K-Wave Collective (Genre: K-pop | Mood: happy | Energy: 0.85)
* "Sunrise City" by Neon Echo (Genre: pop | Mood: happy | Energy: 0.82)
* "Rooftop Lights" by Indigo Parade (Genre: indie pop | Mood: happy | Energy: 0.76)
* "Skyline Sprint" by Indigo Parade (Genre: indie pop | Mood: happy | Energy: 0.74)

(Note: "Island Breeze" by Solara Tide is also happy, but has a lower, more laid-back energy score of 0.58.)
```

**Input:** `"recommend a sad acoustic song"`

**Output:**
```
Based on the provided catalog, there are no songs explicitly listed or tagged as "acoustic."

While there are several sad songs available — such as "Rusty Gate Blues" by Rusty Horizon
(country, sad, low energy) — none of the entries specify an acoustic style, so I cannot
provide an exact match.
```

## Reliability / Guardrail Results

These guardrails run in `answer_query` before any Gemini call is made, and are each covered by an automated test in `tests/test_retrieval.py` (verified via `mock_client.assert_not_called()` — proving no API call happens on rejection).

| Guardrail | Command | Result |
|---|---|---|
| Empty query | `python -c "from src.retrieval import answer_query; from src.recommender import load_songs; print(answer_query('   ', load_songs('data/songs.csv')))"` | `Please enter a question or describe what kind of song you want.` — no API call made |
| Overlong query (>300 chars) | Same, with a 400-character string as the query | `Query is too long (max 300 characters). Please shorten it.` — no API call made |
| Missing `GEMINI_API_KEY` | Same, with the env var unset | `Server misconfiguration: GEMINI_API_KEY is not set.` — no API call made |
| Gemini API failure (network/outage) | Simulated via a mocked exception in tests | `Sorry, something went wrong while generating a recommendation. Please try again.` instead of a crash |
| Grounding / no hallucination | `python -m src.retrieval "recommend a sad acoustic song"` | Correctly reports it can't find an exact match rather than inventing an "acoustic" song that isn't in the catalog (see example above) |

Run `python -m pytest tests/ -v` to re-verify all 21 automated tests, including these guardrails, pass.

## Design Decisions

I built this to only run in the terminal since it requires less dependencies and it's easier to debug. It's not visually pleasing and the user may have hard time running the command to ask the ai, or the basic recommender since you have to input the information in main.py.

## Testing Summary

### What worked

- **Score-based recommender** (`recommend_songs`) — whichs ranks the song data set by genre/mood/energy match; verified output using `data/songs.csv`.
- **Retrieval** (`retrieve`) — correctly surfaced relevant songs for varied free-text queries (`"chill lofi song"`, `"I want something upbeat and happy"`, `"give me a chill song for studying"`).
- **Generation** (Gemini `generate_content` via `gemini-flash-latest`) — produced answers grounded in the retrieved context, with no hallucinated songs observed across test queries.
- **`.env` + `python-dotenv` loading** — verified working even with `GEMINI_API_KEY` explicitly unset from the shell environment, confirming the key loads from the file regardless of shell/session state.
- **Guardrails** — empty/whitespace query, overlong query (>300 chars), and missing API key were each rejected with a clear message instead of crashing.
- **Dual entry points** — `python -m src.main` and `python src/main.py` (direct script execution) both run correctly after adding the `sys.path` fallback.

### What didn't work

| Issue | Root cause | Resolution |
|---|---|---|
| `404 NOT_FOUND` on `gemini-2.5-flash` | Model deprecated for new API keys | Switched to `gemini-flash-latest` |
| `ModuleNotFoundError: No module named 'src'` | Running `python src/main.py` doesn't add the project root to `sys.path` | Added a path fallback at the top of `main.py` |
| Persistent "No API key" errors after setting a Windows user env var | Already-open terminal/tool sessions don't inherit env var changes made after they started — only new OS-level processes do | Switched to a `.env` file loaded via `python-dotenv`, which works regardless of shell state |
| `SyntaxError: invalid syntax` on `python -m src.retrieval "..."` | Command was typed inside the Python `>>>` interactive prompt, not the shell | User error — documented in Troubleshooting above, not a code bug |
| Em dash rendered as `�` in some terminal output | Terminal encoding quirk (not UTF-8) | Cosmetic only; output content is correct |



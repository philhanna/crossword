[WordUseCases](README.md) · `get_ranked_suggestions`

### UC-036: Get Ranked Suggestions for a Word
- **Goal:** See the words that fit a slot, ordered by how much room they leave the crossing words.
- **Preconditions:** The word belongs to a loaded puzzle. An optional typed pattern is at most 200 characters.
- **Main Flow:**
  1. Constructor asks for suggestions, optionally with a pattern and minimum score (`GET /api/puzzles/{name}/words/{seq}/{direction}/suggestions`).
  2. System works out the crossing constraints.
  3. System finds the words that fit them. A regular-expression pattern filters the result further.
  4. System removes duplicates of other words in the puzzle and scored words below the minimum score. If the default minimum would leave nothing, it is not applied.
  5. System sorts by crossing score, then word-list score, highest first.
  6. System returns each word with its `score` and `quality`.
- **Success Outcome:** A ranked list is returned, possibly empty. The puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Pattern too long at step 1:** System rejects the request (400).
  - **A2 — Invalid regular expression at step 3:** System rejects the request (400).
  - **A3 — Puzzle or word not found at step 1:** System returns 404 or 400.

[PuzzleUseCases](README.md) · `get_word_at`

### UC-022: Look Up a Word by Number
- **Goal:** Get one across or down word, with its answer and clue.
- **Preconditions:** The puzzle exists and has a word with that number and direction.
- **Main Flow:**
  1. Constructor selects a word (`GET /api/puzzles/{name}/words/{seq}/{direction}`).
  2. System loads the puzzle.
  3. System finds the word; direction is `across` or `down`, in any case.
  4. System returns the word's squares, answer and clue.
- **Success Outcome:** The word is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — Invalid direction at step 3:** System rejects the request (400).
  - **A3 — No such word at step 3:** System rejects the request (400).

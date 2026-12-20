[PuzzleUseCases](README.md) · `swap_words`

### UC-024: Swap Two Locked Words
- **Goal:** Exchange the letters and clues of two theme words.
- **Preconditions:** A working copy is open in Puzzle mode. Both words are locked, run in the same direction and have the same length.
- **Main Flow:**
  1. Constructor picks two words to swap (`POST /api/puzzles/{name}/words/swap`).
  2. System checks the direction, the mode and both words.
  3. System finds the crossing words whose letters would change.
  4. System exchanges the answers and clues, and clears the clues of those crossing words.
  5. System checks for duplicates and records one undo step.
  6. System saves and returns the puzzle.
- **Success Outcome:** The two words have traded places and are still locked.
- **Alternate Flows:**
  - **A1 — Invalid direction, Grid mode, missing word, unlocked word or different lengths at step 2:** System rejects the request (400). Nothing changes.
  - **A2 — A crossing word that would change is locked at step 3:** System rejects the request (400) naming it.
  - **A3 — The swap would duplicate a word at step 5:** System restores the letters and clues and rejects the request (400).
  - **A4 — Same word twice, or identical answers, at step 4:** Nothing changes and no undo step is recorded.
  - **A5 — Puzzle not found at step 2:** System returns 404.

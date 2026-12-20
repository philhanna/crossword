[PuzzleUseCases](README.md) · `set_word_clue`

### UC-023: Save a Word's Answer, Clue and Lock
- **Goal:** Record the answer and clue of a word, and optionally lock or unlock it.
- **Preconditions:** A working copy is open and the word exists.
- **Main Flow:**
  1. Constructor edits a word and saves it (`PUT /api/puzzles/{name}/words/{seq}/{direction}`).
  2. System finds the word.
  3. If an answer is given, System writes it and checks that no completed word repeats, or nearly repeats, another.
  4. If a lock setting is given, System applies it.
  5. System drops the clues of crossing words whose letters changed.
  6. System keeps the new clue if the word is complete, otherwise clears it.
  7. System saves and returns the puzzle.
- **Success Outcome:** The word is updated. Answer and lock changes can be undone.
- **Alternate Flows:**
  - **A1 — Invalid direction or no such word at step 2:** System rejects the request (400).
  - **A2 — Answer duplicates another word at step 3:** System rejects the request (400) naming both words. Nothing is saved.
  - **A3 — Word is locked and a different answer is given at step 3:** System unlocks it, writes the answer and skips the duplicate check. It stays unlocked unless step 4 locks it again.
  - **A4 — Answer runs through a locked crossing word at step 3:** Letters in locked squares are not overwritten.
  - **A5 — Word is incomplete at step 6:** The clue is discarded.
  - **A6 — Puzzle not found at step 2:** System returns 404.

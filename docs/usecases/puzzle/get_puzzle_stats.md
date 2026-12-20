[PuzzleUseCases](README.md) · `get_puzzle_stats`

### UC-029: View Puzzle Statistics
- **Goal:** Check whether a puzzle is valid and see its basic figures.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor asks for statistics (`GET /api/puzzles/{name}/stats`).
  2. System loads the puzzle.
  3. System checks interlock, unchecked squares, minimum word length and duplicate words.
  4. System returns `valid`, `errors`, `size`, `wordcount`, `blockcount` and `wordlengths`.
- **Success Outcome:** The report is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — A check fails at step 3:** The request still succeeds, with `valid` false and the problems listed in `errors`.

[PuzzleUseCases](README.md) · `load_puzzle`

### UC-002: Load a Puzzle
- **Goal:** Read a stored puzzle so it can be shown or worked on.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor asks for a puzzle by name (`GET /api/puzzles/{name}`).
  2. System reads it from storage and rebuilds the grid, words, clues and history stacks.
  3. System returns the puzzle.
- **Success Outcome:** The puzzle is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404 "Puzzle not found". The request ends.
  - **A2 — Stored data cannot be read at step 2:** System raises `PersistenceError` (500).

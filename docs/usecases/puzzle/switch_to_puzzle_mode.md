[PuzzleUseCases](README.md) · `switch_to_puzzle_mode`

### UC-013: Switch to Puzzle Mode
- **Goal:** Start filling words and writing clues.
- **Preconditions:** A working copy of the puzzle is open.
- **Main Flow:**
  1. Constructor chooses Puzzle mode (`POST /api/puzzles/{name}/mode/puzzle`).
  2. System drops the cached fill order and loads the puzzle.
  3. System marks it as being in Puzzle mode and empties the Puzzle-mode undo and redo history.
  4. System saves and returns the puzzle.
- **Success Outcome:** The puzzle is in Puzzle mode. Grid-mode history is kept.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

[PuzzleUseCases](README.md) · `switch_to_grid_mode`

### UC-012: Switch to Grid Mode
- **Goal:** Start changing the black squares of a puzzle.
- **Preconditions:** A working copy of the puzzle is open.
- **Main Flow:**
  1. Constructor chooses Grid mode (`POST /api/puzzles/{name}/mode/grid`).
  2. System loads the puzzle and marks it as being in Grid mode.
  3. System empties the Grid-mode undo and redo history.
  4. System saves and returns the puzzle.
- **Success Outcome:** The puzzle is in Grid mode. Puzzle-mode history is kept.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

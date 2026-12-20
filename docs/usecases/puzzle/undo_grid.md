[PuzzleUseCases](README.md) · `undo_grid`

### UC-017: Undo a Grid Change
- **Goal:** Reverse the last change to the black squares.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses undo in Grid mode (`POST /api/puzzles/{name}/grid/undo`).
  2. System loads the puzzle.
  3. System restores the previous grid and moves the current one to the redo history.
  4. System saves and returns the puzzle.
- **Success Outcome:** The previous black-square pattern is back.
- **Alternate Flows:**
  - **A1 — Nothing to undo at step 3:** System returns the puzzle unchanged and saves nothing.
  - **A2 — Puzzle not found at step 2:** System returns 404.

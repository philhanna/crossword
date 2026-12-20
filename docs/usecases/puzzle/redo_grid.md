[PuzzleUseCases](README.md) · `redo_grid`

### UC-018: Redo a Grid Change
- **Goal:** Reapply the grid change that was just undone.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses redo in Grid mode (`POST /api/puzzles/{name}/grid/redo`).
  2. System loads the puzzle.
  3. System restores the undone grid and moves the current one to the undo history.
  4. System saves and returns the puzzle.
- **Success Outcome:** The undone grid change is applied again.
- **Alternate Flows:**
  - **A1 — Nothing to redo at step 3:** System returns the puzzle unchanged and saves nothing.
  - **A2 — Puzzle not found at step 2:** System returns 404.

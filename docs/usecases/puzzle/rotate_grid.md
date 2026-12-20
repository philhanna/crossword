[PuzzleUseCases](README.md) · `rotate_grid`

### UC-015: Rotate the Grid
- **Goal:** Turn the black-square pattern a quarter turn counterclockwise.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses to rotate (`POST /api/puzzles/{name}/grid/rotate`).
  2. System records the current grid for undo and discards the redo history.
  3. System rotates the black squares. Letters and circles stay in their squares, except where a square becomes black.
  4. System rebuilds the words, keeping only clues of words whose position and letters are unchanged.
  5. System saves and returns the puzzle.
- **Success Outcome:** The grid is rotated. Word locks are cleared and many clues may be lost.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

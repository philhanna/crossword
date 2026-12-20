[PuzzleUseCases](README.md) · `toggle_black_cell`

### UC-014: Toggle a Black Square
- **Goal:** Turn a white square black, or a black square white, keeping the grid symmetric.
- **Preconditions:** A working copy is open. The square is inside the grid.
- **Main Flow:**
  1. Constructor clicks a square in Grid mode (`PUT /api/puzzles/{name}/grid/cells/{r}/{c}`; the URL counts from zero).
  2. System records the current grid for undo and discards the redo history.
  3. System flips the square and the square opposite it (180° symmetry).
  4. System rebuilds the numbered words, keeping the clue of each word whose position and letters are unchanged.
  5. System saves and returns the puzzle.
- **Success Outcome:** The black-square pattern has changed. Letters and circles in squares that turned black are lost. Word locks are cleared.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

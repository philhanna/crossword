[PuzzleUseCases](README.md) · `set_puzzle_title`

### UC-019: Set the Puzzle Title
- **Goal:** Give the puzzle the title that solvers will see.
- **Preconditions:** A working copy is open. The title may be empty.
- **Main Flow:**
  1. Constructor enters a title (`PUT /api/puzzles/{name}/title`).
  2. System loads the puzzle and sets the title.
  3. System saves the puzzle.
- **Success Outcome:** The title is stored. The change is not on the undo stack.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

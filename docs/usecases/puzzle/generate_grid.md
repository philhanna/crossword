[PuzzleUseCases](README.md) · `generate_grid`

### UC-016: Generate a Random Grid
- **Goal:** Get a valid symmetric grid without drawing it by hand.
- **Preconditions:** A working copy is open and a grid generator is configured. A theme spec (word lengths) is optional.
- **Main Flow:**
  1. Constructor asks for a generated grid, optionally with a spec (`POST /api/puzzles/{name}/grid/generate?spec=…`).
  2. System asks the generator for a grid of the puzzle's size.
  3. System records the old grid for undo and applies the new one.
  4. System saves and returns the puzzle.
- **Success Outcome:** The puzzle has the new grid. Letters under new black squares and word locks are lost. Grid-mode undo can bring back the old pattern, but not those letters.
- **Alternate Flows:**
  - **A1 — No grid matches at step 2:** The route returns a `notice` message instead of a puzzle. The current grid is kept.
  - **A2 — Spec is not a list of numbers at step 1:** The route ignores it and generates without a spec.
  - **A3 — Puzzle not found at step 2:** System returns 404.

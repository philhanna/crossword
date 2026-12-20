[PuzzleUseCases](README.md) · `get_puzzle_preview`

### UC-032: Preview a Puzzle
- **Goal:** See a thumbnail of a puzzle before choosing it.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor highlights a puzzle in a chooser dialog (`GET /api/puzzles/{name}/preview`).
  2. System loads the puzzle.
  3. System draws it as SVG at 0.75 scale.
  4. System builds a heading with the name, word count and the two longest word lengths.
  5. System returns `name`, `heading`, `width` and `svgstr`.
- **Success Outcome:** The preview is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

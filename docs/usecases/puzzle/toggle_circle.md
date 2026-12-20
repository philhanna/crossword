[PuzzleUseCases](README.md) · `toggle_circle`

### UC-021: Circle or Un-circle a Square
- **Goal:** Mark a white square with a circle, or remove the mark.
- **Preconditions:** A working copy is open in Puzzle mode. The square is white and inside the grid.
- **Main Flow:**
  1. Constructor toggles a circle (`PUT /api/puzzles/{name}/cells/{r}/{c}/circle`; the URL counts from zero).
  2. System checks the mode and the square.
  3. System flips the circle and records it for undo.
  4. System saves and returns the puzzle.
- **Success Outcome:** The circle is added or removed. The cached fill order stays valid.
- **Alternate Flows:**
  - **A1 — Puzzle is in Grid mode at step 2:** System rejects the request (400).
  - **A2 — Square is black or outside the grid at step 2:** System rejects the request (400).
  - **A3 — Puzzle not found at step 2:** System returns 404.

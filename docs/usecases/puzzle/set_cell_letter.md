[PuzzleUseCases](README.md) · `set_cell_letter`

### UC-020: Type a Letter in a Square
- **Goal:** Put a letter into one square, or empty it.
- **Preconditions:** A working copy is open. The square is white. The value is one letter or a space.
- **Main Flow:**
  1. Constructor types in a square (`PUT /api/puzzles/{name}/cells/{r}/{c}`; the URL counts from zero).
  2. System checks that the square is not black and the value is a single letter or space.
  3. System writes the letter in upper case and drops the clue of every word whose text changed.
  4. System saves the puzzle.
- **Success Outcome:** The square holds the new value. The change is not on the undo stack.
- **Alternate Flows:**
  - **A1 — Square is black at step 2:** System rejects the request (400).
  - **A2 — Value is not one letter or space at step 2:** System rejects the request (400).
  - **A3 — Square belongs to a locked word at step 3:** The write is silently ignored. The HTTP response still echoes the requested letter.
  - **A4 — Puzzle not found at step 2:** System returns 404.

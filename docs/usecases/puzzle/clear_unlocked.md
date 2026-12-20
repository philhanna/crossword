[PuzzleUseCases](README.md) · `clear_unlocked`

### UC-025: Clear All Unlocked Words
- **Goal:** Empty the grid of everything except the locked words, to start the fill again.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses to clear (`POST /api/puzzles/{name}/clear`).
  2. System drops the cached fill order and loads the puzzle.
  3. System blanks the answer and clue of every unlocked word, as one undo step.
  4. System saves and returns the puzzle.
- **Success Outcome:** Only locked words remain. Letters in squares shared with a locked word are kept.
- **Alternate Flows:**
  - **A1 — Nothing to clear at step 3:** System returns the puzzle unchanged and saves nothing.
  - **A2 — Puzzle not found at step 2:** System returns 404.

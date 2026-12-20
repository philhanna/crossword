[PuzzleUseCases](README.md) · `autofill`

### UC-026: Autofill a Puzzle
- **Goal:** Have the system fill the remaining words from the word list.
- **Preconditions:** A working copy is open and a word list is configured. An area of the grid is optional.
- **Main Flow:**
  1. Constructor asks for an autofill, optionally of a selected area (`POST /api/puzzles/{name}/autofill`).
  2. System loads the puzzle and runs `AutofillUseCases.autofill`.
  3. System saves the filled puzzle and returns it.
- **Success Outcome:** The targeted words are filled, as one undo step. Complete words, locked words and placed letters are unchanged.
- **Alternate Flows:**
  - **A1 — No word list configured at step 2:** System rejects the request (400).
  - **A2 — No fill found at step 2:** System rejects the request (400) with the reason. The puzzle is not changed.
  - **A3 — Puzzle not found at step 2:** System returns 404.

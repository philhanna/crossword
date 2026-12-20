[PuzzleUseCases](README.md) · `open_puzzle_for_editing`

### UC-010: Open a Puzzle for Editing
- **Goal:** Edit a puzzle without changing the saved original until the user saves.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor opens a puzzle (`POST /api/puzzles/{name}/open`).
  2. System loads it and clears its undo and redo history.
  3. System saves it as `__wc__<name>__<8 hex digits>`.
  4. System returns the working copy's name; all further edits target it.
- **Success Outcome:** A working copy exists. The original is unchanged.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404. No working copy is made.

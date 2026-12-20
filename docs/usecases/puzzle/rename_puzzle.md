[PuzzleUseCases](README.md) · `rename_puzzle`

### UC-006: Rename a Puzzle
- **Goal:** Give a puzzle a different name without losing its history.
- **Preconditions:** The puzzle exists. The new name is not blank, not reserved and not in use.
- **Main Flow:**
  1. Constructor enters a new name (`POST /api/puzzles/{name}/rename`).
  2. System validates the new name.
  3. System drops the cached fill order for the old name.
  4. System renames the puzzle in place.
- **Success Outcome:** The puzzle has the new name and keeps its id, state history and attachments.
- **Alternate Flows:**
  - **A1 — New name is blank or starts with `__wc__` at step 2:** System rejects the request (400).
  - **A2 — Puzzle not found at step 4:** System returns 404.
  - **A3 — New name already in use at step 4:** System returns 409. Neither puzzle is changed.

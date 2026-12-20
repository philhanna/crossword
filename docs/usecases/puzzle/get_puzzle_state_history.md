[PuzzleUseCases](README.md) · `get_puzzle_state_history`

### UC-009: View a Puzzle's State History
- **Goal:** Review every recorded save and state change of a puzzle.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor opens the history (`GET /api/puzzles/{name}/state/history`).
  2. System reads all history rows, oldest first.
  3. System returns each row's `id`, state, publisher, dates, comment, time and whether it has restorable content.
- **Success Outcome:** The history is returned (possibly empty). Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.

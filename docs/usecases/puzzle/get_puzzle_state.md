[PuzzleUseCases](README.md) · `get_puzzle_state`

### UC-007: View a Puzzle's Lifecycle State
- **Goal:** Find out where a puzzle is in its lifecycle.
- **Preconditions:** The puzzle exists and has at least one state-history row.
- **Main Flow:**
  1. Constructor asks for the state (`GET /api/puzzles/{name}/state`).
  2. System reads the latest history row.
  3. System returns `state`, `publisher`, `date_submitted` and `date_published`.
- **Success Outcome:** The current state is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — Puzzle has no history row at step 2:** System also returns 404. This happens for an imported puzzle that has never been saved.

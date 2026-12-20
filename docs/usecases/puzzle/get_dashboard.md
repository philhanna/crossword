[PuzzleUseCases](README.md) · `get_dashboard`

### UC-031: View the Dashboard
- **Goal:** See all of the user's puzzles with their key figures at a glance.
- **Preconditions:** None.
- **Main Flow:**
  1. Constructor opens the dashboard (`GET /api/dashboard`).
  2. System reads a summary of each real puzzle, leaving out `__wc__` and `__new__` copies.
  3. System loads each puzzle to get its title, size, word count, longest word lengths and fill percentage.
  4. System returns one row per puzzle, most recently modified first.
- **Success Outcome:** The dashboard data is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — No puzzles at step 2:** System returns an empty list.
  - **A2 — A puzzle has no state history at step 2:** Its state fields are empty.
  - **A3 — A stored puzzle cannot be read at step 3:** The whole request fails (500).

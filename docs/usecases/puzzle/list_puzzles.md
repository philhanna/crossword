[PuzzleUseCases](README.md) · `list_puzzles`

### UC-004: List Puzzles
- **Goal:** See the names of the user's puzzles, optionally only those in one lifecycle state.
- **Preconditions:** None.
- **Main Flow:**
  1. Constructor asks for the list, optionally naming a state (`GET /api/puzzles`).
  2. System checks the state filter. No value, an empty value or `all` means no filter.
  3. System reads the matching names, most recently modified first.
  4. System returns the names.
- **Success Outcome:** A list of names is returned. Nothing is changed. The use case includes working copies (`__wc__…`); the HTTP route removes only `__new__…` names.
- **Alternate Flows:**
  - **A1 — Unknown state at step 2:** System rejects the request (400) "Invalid state".
  - **A2 — A puzzle has no state history at step 3:** It appears in the unfiltered list but in no state-filtered list. This is the case for an imported puzzle that has never been saved.

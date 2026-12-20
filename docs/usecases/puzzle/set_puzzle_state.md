[PuzzleUseCases](README.md) · `set_puzzle_state`

### UC-008: Change a Puzzle's Lifecycle State
- **Goal:** Record that a puzzle has moved to another state, such as submitted or published.
- **Preconditions:** The puzzle exists. `submitted` needs a publisher and a submission date; `published` needs a publication date.
- **Main Flow:**
  1. Constructor picks a state and fills in its fields (`PUT /api/puzzles/{name}/state`).
  2. System validates the state and the required fields.
  3. System drops the cached fill order and adds a history row with a content snapshot.
  4. System returns the new state.
- **Success Outcome:** The puzzle is in the chosen state. A history row without a comment has been added. Any state may follow any other.
- **Alternate Flows:**
  - **A1 — Unknown state at step 2:** System rejects the request (400). Nothing is recorded.
  - **A2 — Required field missing or blank at step 2:** System rejects the request (400) naming the field.
  - **A3 — Puzzle not found at step 3:** System returns 404.

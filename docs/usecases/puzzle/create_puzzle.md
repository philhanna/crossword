[PuzzleUseCases](README.md) · `create_puzzle`

### UC-001: Create a New Puzzle
- **Goal:** Start a new crossword with a blank grid of a chosen size.
- **Preconditions:** The name is not already used by this user and does not start with `__wc__`. The size is at least 1.
- **Main Flow:**
  1. Constructor enters a name and a grid size and asks for a new puzzle (`POST /api/puzzles`).
  2. System validates the name and size.
  3. System builds a blank `size`×`size` puzzle in Grid mode and saves it.
  4. System records the state `draft`, with a snapshot of the content, and returns the puzzle.
- **Success Outcome:** A new blank puzzle exists in the `draft` state, with one state-history row.
- **Alternate Flows:**
  - **A1 — Name starts with `__wc__` at step 2:** System rejects the request (400): the prefix is reserved for working copies. Nothing is saved.
  - **A2 — Name already exists at step 2:** System rejects the request (400) saying the puzzle already exists. The existing puzzle is untouched.
  - **A3 — Size is less than 1 at step 2:** System rejects the request (400). Nothing is saved.
  - **A4 — Storage fails at step 3 or 4:** System returns an error (500). The two writes are separate, so a failure at step 4 leaves a puzzle with no state.

[WordUseCases](README.md) · `get_word_constraints`

### UC-035: Show Crossing-Letter Constraints
- **Goal:** Find which letters each square of a word can take, given the words that cross it.
- **Preconditions:** The word belongs to a loaded puzzle and a word list is loaded.
- **Main Flow:**
  1. Constructor asks for a word's constraints (`GET /api/puzzles/{name}/words/{seq}/{direction}/constraints`).
  2. System takes the word's current letters, overridden by any typed pattern that is not a regular expression.
  3. For each square, System finds the dictionary words that fit the crossing word.
  4. System returns, for each square, the possible letters, their counts and a combined pattern.
- **Success Outcome:** The constraints are returned. The puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Puzzle or word not found at step 1:** System returns 404 or 400.
  - **A2 — No dictionary word fits a crossing word at step 3:** That square's current letter is used (or `.` if it is empty) and its choice count is 1.

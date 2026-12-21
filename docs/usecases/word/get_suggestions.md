[WordUseCases](README.md) · `get_suggestions`

### UC-033: Find Words Matching a Pattern
- **Goal:** List dictionary words that fit a pattern.
- **Preconditions:** A word list is loaded. The pattern is at most 200 characters.
- **Main Flow:**
  1. Constructor enters a pattern such as `?HALE` or a regular expression (`GET /api/words/suggestions`).
  2. If a puzzle word is named, the route limits the search to its length and collects the other complete words to exclude.
  3. System turns the pattern into an anchored regular expression and searches the word list.
  4. System removes duplicates and near-duplicates of excluded words, and scored words below the minimum score. If the default minimum would leave nothing, it is not applied.
  5. System returns the matching words.
- **Success Outcome:** A list of lower-case words is returned, possibly empty. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Pattern too long at step 3:** System rejects the request (400).
  - **A2 — Invalid regular expression at step 3:** System rejects the request (400) "Invalid pattern".
  - **A3 — Named puzzle or word not found at step 2:** System returns 404 for the puzzle or 400 for the word.

[WordUseCases](README.md) · `get_other_complete_words`

### UC-038: List the Other Completed Words
- **Goal:** Get the words already used in a puzzle, so they are not suggested again.
- **Preconditions:** The word belongs to a loaded puzzle.
- **Main Flow:**
  1. Calling code passes a word.
  2. System collects every completed across and down word except that one.
  3. System returns their texts in upper case.
- **Success Outcome:** A list of texts is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — No other word is complete at step 2:** System returns an empty list.

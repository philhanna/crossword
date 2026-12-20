[AutofillUseCases](README.md) · `autofill`

### UC-057: Fill a Puzzle's Incomplete Words
- **Goal:** Find words for every unfinished slot, or for the slots in one area.
- **Preconditions:** A puzzle is in memory and a word list is loaded. No `user_id` is needed.
- **Main Flow:**
  1. Calling code (`PuzzleUseCases.autofill`) passes the puzzle, with an optional time limit (default 10 seconds), seed, area and minimum word score (default: the `min_word_score` setting).
  2. System checks the area and picks the words to fill: the incomplete ones with a blank square in the area.
  3. System checks that no locked word would need letters and that each affected slot has a candidate.
  4. System searches, filling the most constrained slot first and restarting in a new order when stuck.
  5. System writes all the words into the puzzle as one undo step.
  6. System returns an `AutofillResult` with the fills and the seed.
- **Success Outcome:** The targeted words are filled with no repeats or plain plurals. The puzzle is not saved by this method.
- **Alternate Flows:**
  - **A1 — Area is outside the grid at step 2:** System raises `AutofillError`.
  - **A2 — Nothing to fill at step 2:** The result carries the message "There is nothing to fill"; the puzzle is unchanged.
  - **A3 — A locked, unfilled word is in the way at step 3:** The result says which word to unlock or fill.
  - **A4 — A slot has no candidates at step 3:** The result names the slot and its pattern.
  - **A5 — No fill is possible, or time runs out, at step 4:** The result gives the reason and the hardest slot; the puzzle is unchanged. If a minimum score is in force (the setting, or the caller's `min_score` override), the message suggests lowering it.

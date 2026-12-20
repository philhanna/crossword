[CompareUseCases](README.md) · `puzzle_lines`

### UC-054: Render a Puzzle as Comparable Lines
- **Goal:** Turn a puzzle into the plain-text lines that comparison works on.
- **Preconditions:** A puzzle is in memory. No `user_id` is needed (static method).
- **Main Flow:**
  1. Calling code passes a puzzle.
  2. System writes the title line.
  3. System writes an `Across` heading and one line per word: number, `A`, answer (blanks as `.`) and clue.
  4. System writes a `Down` heading and the Down words in the same form.
  5. System returns the lines.
- **Success Outcome:** A list of lines is returned. Nothing is changed.
- **Alternate Flows:**
  - **A1 — No title at step 2:** The line is `Title: `.
  - **A2 — Word has no clue at step 3 or 4:** The line ends after the answer.

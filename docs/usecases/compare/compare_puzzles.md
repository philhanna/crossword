[CompareUseCases](README.md) · `compare_puzzles`

### UC-053: Compare Two Puzzles
- **Goal:** See how the titles, answers and clues of two puzzles differ.
- **Preconditions:** Each source is a puzzle name, a saved version (`NAME@N`) or an import file. The two have the same size and black squares.
- **Main Flow:**
  1. User runs `python3 tools/user/compare_puzzles.py <first> <second>`.
  2. System loads both puzzles.
  3. System checks that sizes and black squares match.
  4. System compares the title, then the Across words and clues, then the Down ones.
  5. System returns each changed line as a `-` (first) and `+` (second) pair; the tool prints them.
- **Success Outcome:** The differences are printed (exit status 1), or "The puzzles are the same." (exit status 0). Nothing is changed.
- **Alternate Flows:**
  - **A1 — A puzzle, version or file cannot be loaded at step 2:** System raises `PuzzleCompareError`; the tool prints it and exits with status 2.
  - **A2 — Version number out of range, or no saved versions, at step 2:** Same, with the valid range when there is one.
  - **A3 — Sizes or black squares differ at step 3:** Same, naming the sizes or up to five differing squares.

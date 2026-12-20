[CompareUseCases](README.md) · `list_versions`

### UC-055: List a Puzzle's Comparable Versions
- **Goal:** Find the version numbers that can be used in a comparison.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. User runs `python3 tools/user/compare_puzzles.py --history <name>`.
  2. System reads the puzzle's state history.
  3. System keeps the rows that have saved content and numbers them from 1, oldest first.
  4. System returns `number`, `back`, `id`, `state`, `comment` and `changed_at`; the tool prints them newest first.
- **Success Outcome:** The versions are listed. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found or storage fails at step 2:** System raises `PuzzleCompareError`; the tool exits with status 2.
  - **A2 — No rows with content at step 3:** System returns an empty list; the tool says there are no saved versions.

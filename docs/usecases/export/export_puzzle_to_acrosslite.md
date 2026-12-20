[ExportUseCases](README.md) · `export_puzzle_to_acrosslite`

### UC-039: Export a Puzzle to AcrossLite Text
- **Goal:** Download the puzzle as AcrossLite `.txt` text.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor chooses the export (`GET /api/export/puzzles/{name}/acrosslite`).
  2. System loads the saved puzzle.
  3. System renders it with the export adapter.
  4. System returns the result, which the browser downloads as `{name}.txt`.
- **Success Outcome:** The file is produced. The stored puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — Rendering fails at step 3:** The adapter raises `ExportError`; System returns 500 with the message.

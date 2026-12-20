[ExportUseCases](README.md) · `export_puzzle_to_solved_pdf`

### UC-043: Export a Puzzle to a Solved PDF
- **Goal:** Download a PDF with the filled grid and the clues.
- **Preconditions:** The puzzle exists and belongs to the user. Chrome or Chromium is installed.
- **Main Flow:**
  1. Constructor chooses the export (`GET /api/export/puzzles/{name}/solved-pdf`).
  2. System loads the saved puzzle.
  3. System renders it with the export adapter.
  4. System returns the result, which the browser downloads as `{name}-solution.pdf`.
- **Success Outcome:** The file is produced. The stored puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — Chrome or Chromium not found, or PDF generation fails, at step 3:** The adapter raises `ExportError`; System returns 500 with the message.

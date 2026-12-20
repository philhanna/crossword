[ExportUseCases](README.md) · `export_puzzle_to_nytimes`

### UC-041: Export a Puzzle to a New York Times Submission PDF
- **Goal:** Download a PDF in New York Times submission format.
- **Preconditions:** The puzzle exists and belongs to the user. Chrome or Chromium is installed.
- **Main Flow:**
  1. Constructor chooses the export (`GET /api/export/puzzles/{name}/nytimes`).
  2. System loads the saved puzzle.
  3. System renders it with the export adapter.
  4. System returns the result, which the browser downloads as `<author surname>_{name}.pdf` (`nytimes_{name}.pdf` if no author name is set).
- **Success Outcome:** The file is produced. The stored puzzle is not changed.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 2:** System returns 404.
  - **A2 — Chrome or Chromium not found, or PDF generation fails, at step 3:** The adapter raises `ExportError`; System returns 500 with the message.

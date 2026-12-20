[ImportUseCases](README.md) · `import_puzzle_from_puz`

### UC-051: Import a Puzzle from AcrossLite Binary (.puz)
- **Goal:** Create a new puzzle from a `.puz` file.
- **Preconditions:** The name is not already used and does not start with `__wc__`. The user has the file.
- **Main Flow:**
  1. Constructor chooses the file and a name; the browser posts both (`POST /api/import/puz`).
  2. System checks that the name is new and not reserved.
  3. System parses the content into a puzzle.
  4. System saves it under the name and logs the import.
- **Success Outcome:** A new puzzle exists. No state-history row is written, so it has no lifecycle state until it is first saved.
- **Alternate Flows:**
  - **A1 — Name or file content missing at step 1:** The route rejects the request (400).
  - **A2 — Content is not valid base64 at step 1:** The route returns 500 "Invalid base64 encoding".
  - **A3 — Name reserved or already in use at step 2:** System rejects the request (400). Nothing is saved.
  - **A4 — Content cannot be parsed, such as a file that is not a readable `.puz`, at step 3:** System rejects the request (400) with the parser's message. Nothing is saved.
  - **A5 — Saving fails at step 4:** System rejects the request (400).

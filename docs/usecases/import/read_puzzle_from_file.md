[ImportUseCases](README.md) · `read_puzzle_from_file`

### UC-052: Read a Puzzle File Without Saving It
- **Goal:** Load a puzzle file into memory, for example to compare it with another puzzle.
- **Preconditions:** The file is on this computer and has a `.txt`, `.puz`, `.ipuz`, `.xd` or `.xml` extension.
- **Main Flow:**
  1. Calling code (puzzle comparison) passes a file path.
  2. System picks the parser from the extension.
  3. System reads the file: as bytes for `.puz`, otherwise as UTF-8 text.
  4. System parses it and returns the puzzle.
- **Success Outcome:** A puzzle object is returned. Nothing is stored.
- **Alternate Flows:**
  - **A1 — Unknown extension at step 2:** System raises `PuzzleImportError`.
  - **A2 — File missing or unreadable at step 3:** System raises `PuzzleImportError`.
  - **A3 — Text file is not valid UTF-8 at step 3:** A `UnicodeDecodeError` escapes; it is not turned into `PuzzleImportError`.
  - **A4 — Content cannot be parsed at step 4:** System raises `PuzzleImportError`.

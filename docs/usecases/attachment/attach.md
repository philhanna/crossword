[AttachmentUseCases](README.md) · `attach`

### UC-058: Attach a File to a Puzzle
- **Goal:** Keep a file with a puzzle, with its versions stored in the database.
- **Preconditions:** The puzzle is saved (not a working copy). The file is inside the home folder, not hidden, and at most 5 MB.
- **Main Flow:**
  1. Constructor enters the file's full path (`POST /api/puzzles/{name}/attachments`).
  2. System checks the puzzle name and the path.
  3. System reads the file.
  4. System stores the link and the first version (zipped, with its SHA-256 and size).
  5. System returns the attachment and its status.
- **Success Outcome:** The attachment is listed for the puzzle. The file stays on disk (`checked_out`).
- **Alternate Flows:**
  - **A1 — Request from another site or host name at step 1:** System returns 403.
  - **A2 — Puzzle not saved yet at step 2:** System rejects the request (400).
  - **A3 — Path is empty, relative, hidden or outside the home folder at step 2:** System rejects the request (400).
  - **A4 — File missing, unreadable or too large at step 3:** System rejects the request (400).
  - **A5 — Puzzle not found at step 4:** System returns 404.
  - **A6 — An attachment with that file name exists at step 4:** System returns 409.

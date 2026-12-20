[AttachmentUseCases](README.md) · `list_attachments`

### UC-059: List a Puzzle's Attachments
- **Goal:** See what is attached and whether each file on disk matches the stored copy.
- **Preconditions:** The puzzle is saved (not a working copy).
- **Main Flow:**
  1. Constructor opens the attachments (`GET /api/puzzles/{name}/attachments`).
  2. System reads the puzzle's attachments.
  3. For each, System compares any file on disk with the latest version.
  4. System returns each with status `stored`, `checked_out`, `changed` or `unreadable`.
- **Success Outcome:** The list is returned. No new versions are stored.
- **Alternate Flows:**
  - **A1 — Request from another site or host name at step 1:** System returns 403.
  - **A2 — Working copy named at step 1:** System rejects the request (400).
  - **A3 — Puzzle not found at step 2:** System returns 404.
  - **A4 — A file cannot be read at step 3:** That attachment is reported `unreadable` with the reason; the others are unaffected.

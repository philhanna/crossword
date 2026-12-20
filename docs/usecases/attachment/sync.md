[AttachmentUseCases](README.md) · `sync`

### UC-060: Store Changed Attachments
- **Goal:** Save a new version of every attached file that has changed on disk.
- **Preconditions:** The puzzle is saved (not a working copy).
- **Main Flow:**
  1. The app or constructor asks for a sync (`POST /api/puzzles/{name}/attachments/sync`).
  2. System reads each attached file that is on disk.
  3. System stores a new version where the contents differ from the latest one.
  4. System reports `stored`, `unchanged`, `checked_in` or `unreadable` for each.
- **Success Outcome:** Changed files have new versions. No files are altered.
- **Alternate Flows:**
  - **A1 — Request from another site or host name at step 1:** System returns 403.
  - **A2 — Working copy named at step 1:** System rejects the request (400).
  - **A3 — Puzzle not found at step 2:** System returns 404.
  - **A4 — A file cannot be read at step 2:** It is reported `unreadable`; the others are still synced.

[AttachmentUseCases](README.md) · `relink`

### UC-062: Point an Attachment at Another Path
- **Goal:** Follow a file that moved, or choose where the next check out will write, keeping all versions.
- **Preconditions:** The puzzle is saved and the attachment exists. The new path is allowed; no file need be there.
- **Main Flow:**
  1. Constructor enters the new path (`PUT /api/puzzles/{name}/attachments/{attachment_id}/path`).
  2. System checks the path and reads the file there, if any.
  3. System updates the attachment's name and path.
  4. If a file was read, System stores it as a new version when it differs.
  5. System returns the attachment and its status.
- **Success Outcome:** The attachment points at the new path with its history intact.
- **Alternate Flows:**
  - **A1 — Path not allowed at step 2:** System rejects the request (400).
  - **A2 — Existing file unreadable or too large at step 2:** System rejects the request (400). Nothing changes.
  - **A3 — Attachment not found at step 3:** System returns 404.
  - **A4 — Another attachment already has that file name at step 3:** System returns 409.

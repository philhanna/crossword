[AttachmentUseCases](README.md) · `check_in`

### UC-061: Check In an Attached File
- **Goal:** Store the file's latest contents and remove it from disk.
- **Preconditions:** The puzzle is saved and the attached file is on disk.
- **Main Flow:**
  1. Constructor chooses check in (`POST /api/puzzles/{name}/attachments/{attachment_id}/checkin`).
  2. System reads the file and stores a new version if it changed.
  3. System reads the stored copy back and confirms that it matches the file on disk.
  4. System deletes the file.
  5. System returns the attachment, now `stored`.
- **Success Outcome:** The database holds the latest contents and the file is gone from disk.
- **Alternate Flows:**
  - **A1 — Attachment not found at step 2:** System returns 404.
  - **A2 — File missing, unreadable or too large at step 2:** System rejects the request (400). Nothing is deleted.
  - **A3 — File changes during check-in at step 3:** System rejects the request (400) asking to try again. The file is kept.
  - **A4 — File cannot be deleted at step 4:** System rejects the request (400). The stored version remains.

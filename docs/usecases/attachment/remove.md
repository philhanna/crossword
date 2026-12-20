[AttachmentUseCases](README.md) · `remove`

### UC-063: Remove an Attachment
- **Goal:** Stop keeping a file with a puzzle.
- **Preconditions:** The puzzle is saved and the attachment exists.
- **Main Flow:**
  1. Constructor chooses to remove it (`DELETE /api/puzzles/{name}/attachments/{attachment_id}`).
  2. System deletes the attachment and all its stored versions.
  3. System confirms.
- **Success Outcome:** The stored history is gone for good. Any file on disk is left alone.
- **Alternate Flows:**
  - **A1 — Request from another site or host name at step 1:** System returns 403.
  - **A2 — Working copy named at step 1:** System rejects the request (400).
  - **A3 — Attachment not found at step 2:** System returns 404.

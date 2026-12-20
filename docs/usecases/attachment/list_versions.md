[AttachmentUseCases](README.md) · `list_versions`

### UC-064: List an Attachment's Versions
- **Goal:** See the stored versions of an attached file.
- **Preconditions:** The puzzle is saved and the attachment exists.
- **Main Flow:**
  1. Constructor opens the versions (`GET /api/puzzles/{name}/attachments/{attachment_id}/versions`).
  2. System checks that the attachment belongs to the puzzle.
  3. System returns each version's `id`, `size` and `stored_at`, newest first.
- **Success Outcome:** The versions are listed. Nothing is changed.
- **Alternate Flows:**
  - **A1 — Working copy named at step 1:** System rejects the request (400).
  - **A2 — Attachment not found at step 2:** System returns 404.

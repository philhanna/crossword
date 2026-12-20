[AttachmentUseCases](README.md) · `restore`

### UC-065: Check Out or Restore an Attached File
- **Goal:** Write a stored version to disk, to work on it or to go back to an earlier one.
- **Preconditions:** The puzzle is saved, the attachment exists and the target folder exists.
- **Main Flow:**
  1. Constructor checks out the latest version or restores a chosen one (`POST /api/puzzles/{name}/attachments/{attachment_id}/restore`).
  2. System reads and unzips the version.
  3. System picks the target: the given path, or the attachment's own.
  4. System writes the file and returns `needs_confirm: false`.
- **Success Outcome:** The target file holds that version. The attachment's stored path is unchanged, even if another path was given.
- **Alternate Flows:**
  - **A1 — Attachment or version not found at step 2:** System returns 404.
  - **A2 — Target path not allowed at step 3:** System rejects the request (400).
  - **A3 — Target holds different contents and `overwrite` is false, at step 4:** Nothing is written. System returns `needs_confirm: true`, the path and whether the current contents are already stored; the constructor may repeat with `overwrite`.
  - **A4 — Folder missing or file cannot be written at step 4:** System rejects the request (400).

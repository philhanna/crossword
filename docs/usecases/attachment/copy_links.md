[AttachmentUseCases](README.md) · `copy_links`

### UC-066: Carry Attachments Over to a New Puzzle
- **Goal:** Give a puzzle created by Save As the same attached files.
- **Preconditions:** Both puzzles exist. The target is new.
- **Main Flow:**
  1. Calling code (the copy route) passes the source and target names after a Save As.
  2. System reads the source's attachments.
  3. For each, System adds the same name and path to the target, with the latest version only.
- **Success Outcome:** The target has the same links, each with one version. The source is unchanged. Unlike the other methods, this one does not reject working copies.
- **Alternate Flows:**
  - **A1 — Source has no attachments at step 2:** Nothing is added.
  - **A2 — Source not found at step 2:** System returns 404. The new puzzle has already been saved by then.
  - **A3 — Target already has an attachment with the same name at step 3:** System returns 409; links added before it remain.

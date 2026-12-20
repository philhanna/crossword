[PuzzleUseCases](README.md) · `delete_puzzle`

### UC-003: Delete a Puzzle
- **Goal:** Permanently remove a puzzle that is no longer wanted.
- **Preconditions:** The puzzle exists and belongs to the user.
- **Main Flow:**
  1. Constructor chooses a puzzle to delete (`DELETE /api/puzzles/{name}`).
  2. System drops any cached fill order for it.
  3. System deletes the puzzle, along with its state history, attachments and attachment versions.
  4. System confirms the deletion.
- **Success Outcome:** The puzzle and everything stored under it are gone. Attached files on disk are left alone. This cannot be undone.
- **Alternate Flows:**
  - **A1 — Puzzle not found at step 3:** System returns 404. Nothing is deleted.

[PuzzleUseCases](README.md) · `copy_puzzle`

### UC-005: Save a Puzzle (Save and Save As)
- **Goal:** Keep the work in a working copy under the puzzle's own name, or under a new one.
- **Preconditions:** The source puzzle exists. A non-empty comment describes the change.
- **Main Flow:**
  1. Constructor saves, giving a target name and a comment (`POST /api/puzzles/{name}/copy`).
  2. System checks that the target name and comment are not blank and the name is not reserved.
  3. System loads the source, clears its undo and redo history, and drops the clues of incomplete words.
  4. System saves the result under the target name, replacing any puzzle already there.
  5. System records a state-history row with the comment and a content snapshot. A puzzle in `draft`, `filled` or `finished` has its state worked out again from its contents; `submitted`, `published` and `archived` keep their state, publisher and dates.
  6. For Save As to a new name, the HTTP route also copies the attachment links (see `copy_links`).
- **Success Outcome:** The target puzzle holds the source's content and has a new history row.
- **Alternate Flows:**
  - **A1 — Blank name or comment at step 2:** System rejects the request (400). Nothing is saved.
  - **A2 — Target name starts with `__wc__` at step 2:** System rejects the request (400).
  - **A3 — Source not found at step 3:** System returns 404.
  - **A4 — Target name already in use at step 4:** The existing puzzle is overwritten without a prompt from the use case. It keeps its own attachments.

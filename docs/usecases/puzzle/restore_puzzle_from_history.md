[PuzzleUseCases](README.md) · `restore_puzzle_from_history`

### UC-011: Open an Old Version of a Puzzle
- **Goal:** Look at, and optionally keep, an earlier snapshot of a puzzle.
- **Preconditions:** The puzzle exists and the chosen history row belongs to it and has saved content.
- **Main Flow:**
  1. Constructor picks a history row to restore (`POST /api/puzzles/{name}/state/history/{history_id}/restore`).
  2. System reads that row's content snapshot.
  3. System saves it as a new working copy with empty undo and redo history.
  4. Constructor reviews it and then saves it or closes it, as with any working copy.
- **Success Outcome:** A working copy holds the old content. The live puzzle and its state are unchanged.
- **Alternate Flows:**
  - **A1 — Row not found, belongs to another puzzle, or has no content at step 2:** System returns 404. No working copy is made. Rows older than content snapshots have none.

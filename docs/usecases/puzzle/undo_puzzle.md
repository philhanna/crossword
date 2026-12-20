[PuzzleUseCases](README.md) · `undo_puzzle`

### UC-027: Undo a Puzzle Change
- **Goal:** Reverse the last change made in Puzzle mode.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses undo (`POST /api/puzzles/{name}/undo`).
  2. System loads the puzzle.
  3. System reverses the last answer, lock, clear, autofill, swap or circle change and puts it on the redo stack.
  4. System drops the clues of crossing words whose letters changed. Undoing a clear or autofill skips this step.
  5. System saves and returns the puzzle.
- **Success Outcome:** The last change is reversed.
- **Alternate Flows:**
  - **A1 — Nothing to undo at step 3:** System returns the puzzle unchanged and saves nothing.
  - **A2 — Puzzle not found at step 2:** System returns 404.

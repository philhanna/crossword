[PuzzleUseCases](README.md) · `redo_puzzle`

### UC-028: Redo a Puzzle Change
- **Goal:** Reapply the change that was just undone.
- **Preconditions:** A working copy is open.
- **Main Flow:**
  1. Constructor chooses redo (`POST /api/puzzles/{name}/redo`).
  2. System loads the puzzle.
  3. System reapplies the last undone change and puts it back on the undo stack.
  4. System drops the clues of crossing words whose letters changed. Redoing a clear or autofill skips this step.
  5. System saves and returns the puzzle.
- **Success Outcome:** The change is applied again.
- **Alternate Flows:**
  - **A1 — Nothing to redo at step 3:** System returns the puzzle unchanged and saves nothing.
  - **A2 — Puzzle not found at step 2:** System returns 404.

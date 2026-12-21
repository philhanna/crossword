[CompareUseCases](README.md) · `unsaved_changes`

### UC-067: Show What a Save Would Change
- **Goal:** Help the user describe a save by showing how the puzzle differs from its saved version.
- **Preconditions:** The saved puzzle and its working copy exist and belong to the user.
- **Main Flow:**
  1. User chooses Save or Save As in the editor.
  2. System loads the saved puzzle and the working copy.
  3. System drops the clues of incomplete words from the working copy, as saving would.
  4. System lists the differences in size, title, black squares, circles and words. Words are matched by direction and starting square.
  5. System summarizes the differences in plain English, one sentence per kind of change. Words are matched by the squares they cover.
  6. The "What changed?" dialog shows the summary. "Show details" reveals the lines, removed ones in red and added ones in green.
- **Success Outcome:** The differences are shown. Nothing is changed.
- **Alternate Flows:**
  - **A1 — A puzzle can't be loaded at step 2:** System raises `PuzzleCompareError`; the dialog opens without a diff.
  - **A2 — Nothing differs at step 4:** The dialog says there are no differences.

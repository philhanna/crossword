# PuzzleUseCases

[All use cases](../usecases.md)

- **Source:** [puzzle_use_cases.py](../../../crossword/usecases/puzzle_use_cases.py)
- **Injected ports:** `PersistencePort`, optionally `word_uc` (`WordUseCases`), `grid_generator`, `autofill_uc` (`AutofillUseCases`)

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

CRUD on puzzles, grid editing, word/clue editing, undo/redo, lifecycle state,
and dashboard/preview/stats queries.

| Method | Returns | Description |
|---|---|---|
| [`create_puzzle(name, size)`](create_puzzle.md) | `None` | Create a new puzzle with a blank `size`×`size` grid in Grid mode; sets state to `DRAFT`. |
| [`load_puzzle(name)`](load_puzzle.md) | `Puzzle` | Load a puzzle from storage. |
| [`delete_puzzle(name)`](delete_puzzle.md) | `None` | Delete a puzzle. |
| [`list_puzzles(state=None)`](list_puzzles.md) | `list[str]` | List a user's puzzle names, most recent first; optionally filtered by lifecycle state. |
| [`copy_puzzle(source_name, new_name, comment)`](copy_puzzle.md) | `Puzzle` | Copy a puzzle under a new name, clearing undo/redo history; backs both Save (working copy → saved name) and Save As. Records a state-history snapshot; `comment` is required. |
| [`rename_puzzle(old_name, new_name)`](rename_puzzle.md) | `None` | Rename a puzzle in place, preserving id and state. |
| [`get_puzzle_state(name)`](get_puzzle_state.md) | `dict` | Get `{state, publisher, date_submitted, date_published}`. |
| [`set_puzzle_state(name, state, ...)`](set_puzzle_state.md) | `dict` | Apply a user-driven lifecycle transition (validates required fields for `submitted`/`published`). |
| [`get_puzzle_state_history(name)`](get_puzzle_state_history.md) | `list[dict]` | Every state-history row for a puzzle, oldest first. |
| [`open_puzzle_for_editing(name)`](open_puzzle_for_editing.md) | `str` | Create a `__wc__<name>__<uuid8>` working copy for editing; returns its name. |
| [`restore_puzzle_from_history(name, history_id)`](restore_puzzle_from_history.md) | `str` | Open an old state-history snapshot as a new working copy, without touching the live puzzle. |
| [`switch_to_grid_mode(name)`](switch_to_grid_mode.md) | `Puzzle` | Enter Grid mode; resets Grid-mode undo/redo. |
| [`switch_to_puzzle_mode(name)`](switch_to_puzzle_mode.md) | `Puzzle` | Enter Puzzle mode; resets Puzzle-mode undo/redo. |
| [`toggle_black_cell(name, r, c)`](toggle_black_cell.md) | `Puzzle` | Toggle a black cell in the grid. |
| [`rotate_grid(name)`](rotate_grid.md) | `Puzzle` | Rotate the grid 90° counterclockwise. |
| [`generate_grid(name, spec=None)`](generate_grid.md) | `Puzzle` | Generate a random valid symmetric grid via `grid_generator`. |
| [`undo_grid(name)`](undo_grid.md) | `Puzzle` | Undo the last Grid-mode operation. |
| [`redo_grid(name)`](redo_grid.md) | `Puzzle` | Redo the last undone Grid-mode operation. |
| [`set_puzzle_title(name, title)`](set_puzzle_title.md) | `Puzzle` | Set the puzzle title. |
| [`set_cell_letter(name, r, c, letter)`](set_cell_letter.md) | `Puzzle` | Set a single cell's letter (`A`–`Z` or space); rejects black cells. |
| [`toggle_circle(name, r, c)`](toggle_circle.md) | `Puzzle` | Circle or un-circle a white square (Puzzle mode only; refused in Grid mode). Undo-tracked; doesn't invalidate the fill order. |
| [`get_word_at(name, seq, direction)`](get_word_at.md) | `Word` | Look up an across/down word by numbered cell. |
| [`set_word_clue(name, seq, direction, clue, text=None, locked=None)`](set_word_clue.md) | `Puzzle` | Set a word's clue and, optionally, its text and/or locked state (both undo-tracked). |
| [`swap_words(name, direction, seq_a, seq_b)`](swap_words.md) | `Puzzle` | Swap the letters and clues of two locked words of the same direction and length (Puzzle mode only). Both stay locked; crossing words whose letters change lose their clue; refused if a locked crossing word would change or a duplicate would result. One undo step. |
| [`clear_unlocked(name)`](clear_unlocked.md) | `Puzzle` | Blank text and clue of every unlocked word, leaving locked words untouched. |
| [`autofill(name, time_limit=None, seed=None, area=None, min_score=None)`](autofill.md) | `Puzzle` | Fill every incomplete word from the word list (see [autofill.md](../../dev/autofill.md)), or, given an `Area`, only the words with a blank square inside it (see [autofill_area.md](../../dev/autofill_area.md)). All or nothing: raises `AutofillError` with the reason and saves nothing if no fill is found. One undo step. |
| [`undo_puzzle(name)`](undo_puzzle.md) | `Puzzle` | Undo the last Puzzle-mode operation. |
| [`redo_puzzle(name)`](redo_puzzle.md) | `Puzzle` | Redo the last undone Puzzle-mode operation. |
| [`get_puzzle_stats(name)`](get_puzzle_stats.md) | `dict` | Validation results and statistics (`valid`, `errors`, `size`, `wordcount`, `blockcount`, `wordlengths`). |
| [`get_fill_order(name, top_n=10)`](get_fill_order.md) | `dict` | Ranked list of slots that are good candidates to fill next (cached per puzzle until invalidated by an edit). |
| [`get_dashboard()`](get_dashboard.md) | `dict` | Summary metadata (state, size, word count, fill %, top word lengths, ...) for every real puzzle owned by the user. |
| [`get_puzzle_preview(name)`](get_puzzle_preview.md) | `dict` | Scaled-down SVG thumbnail and summary heading, used by the chooser dialogs. |

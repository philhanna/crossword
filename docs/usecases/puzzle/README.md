# PuzzleUseCases

[All use cases](../usecases.md)

- **Source:** [puzzle_use_cases.py](../../../crossword/use_cases/puzzle_use_cases.py)
- **Injected ports:** `PersistencePort`, optionally `word_uc` (`WordUseCases`), `grid_generator`, `autofill_uc` (`AutofillUseCases`)

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

CRUD on puzzles, grid editing, word/clue editing, undo/redo, lifecycle state,
and dashboard/preview/stats queries.

| Method | Returns | Description |
|---|---|---|
| `create_puzzle(name, size)` | `None` | Create a new puzzle with a blank `size`×`size` grid in Grid mode; sets state to `DRAFT`. |
| `load_puzzle(name)` | `Puzzle` | Load a puzzle from storage. |
| `delete_puzzle(name)` | `None` | Delete a puzzle. |
| `list_puzzles(state=None)` | `list[str]` | List a user's puzzle names, most recent first; optionally filtered by lifecycle state. |
| `copy_puzzle(source_name, new_name, comment)` | `Puzzle` | Copy a puzzle under a new name, clearing undo/redo history; backs both Save (working copy → saved name) and Save As. Records a state-history snapshot; `comment` is required. |
| `rename_puzzle(old_name, new_name)` | `None` | Rename a puzzle in place, preserving id and state. |
| `get_puzzle_state(name)` | `dict` | Get `{state, publisher, date_submitted, date_published}`. |
| `set_puzzle_state(name, state, ...)` | `dict` | Apply a user-driven lifecycle transition (validates required fields for `submitted`/`published`). |
| `get_puzzle_state_history(name)` | `list[dict]` | Every state-history row for a puzzle, oldest first. |
| `open_puzzle_for_editing(name)` | `str` | Create a `__wc__<name>__<uuid8>` working copy for editing; returns its name. |
| `restore_puzzle_from_history(name, history_id)` | `str` | Open an old state-history snapshot as a new working copy, without touching the live puzzle. |
| `switch_to_grid_mode(name)` | `Puzzle` | Enter Grid mode; resets Grid-mode undo/redo. |
| `switch_to_puzzle_mode(name)` | `Puzzle` | Enter Puzzle mode; resets Puzzle-mode undo/redo. |
| `toggle_black_cell(name, r, c)` | `Puzzle` | Toggle a black cell in the grid. |
| `rotate_grid(name)` | `Puzzle` | Rotate the grid 90° counterclockwise. |
| `generate_grid(name, spec=None)` | `Puzzle` | Generate a random valid symmetric grid via `grid_generator`. |
| `undo_grid(name)` | `Puzzle` | Undo the last Grid-mode operation. |
| `redo_grid(name)` | `Puzzle` | Redo the last undone Grid-mode operation. |
| `set_puzzle_title(name, title)` | `Puzzle` | Set the puzzle title. |
| `set_cell_letter(name, r, c, letter)` | `Puzzle` | Set a single cell's letter (`A`–`Z` or space); rejects black cells. |
| `toggle_circle(name, r, c)` | `Puzzle` | Circle or un-circle a white square (Puzzle mode only; refused in Grid mode). Undo-tracked; doesn't invalidate the fill order. |
| `get_word_at(name, seq, direction)` | `Word` | Look up an across/down word by numbered cell. |
| `set_word_clue(name, seq, direction, clue, text=None, locked=None)` | `Puzzle` | Set a word's clue and, optionally, its text and/or locked state (both undo-tracked). |
| `swap_words(name, direction, seq_a, seq_b)` | `Puzzle` | Swap the letters and clues of two locked words of the same direction and length (Puzzle mode only). Both stay locked; crossing words whose letters change lose their clue; refused if a locked crossing word would change or a duplicate would result. One undo step. |
| `clear_unlocked(name)` | `Puzzle` | Blank text and clue of every unlocked word, leaving locked words untouched. |
| `autofill(name, time_limit=None, seed=None, area=None)` | `Puzzle` | Fill every incomplete word from the word list (see [autofill.md](../../dev/autofill.md)), or, given an `Area`, only the words with a blank square inside it (see [autofill_area.md](../../dev/autofill_area.md)). All or nothing: raises `AutofillError` with the reason and saves nothing if no fill is found. One undo step. |
| `undo_puzzle(name)` | `Puzzle` | Undo the last Puzzle-mode operation. |
| `redo_puzzle(name)` | `Puzzle` | Redo the last undone Puzzle-mode operation. |
| `get_puzzle_stats(name)` | `dict` | Validation results and statistics (`valid`, `errors`, `size`, `wordcount`, `blockcount`, `wordlengths`). |
| `get_fill_order(name, top_n=10)` | `dict` | Ranked list of slots that are good candidates to fill next (cached per puzzle until invalidated by an edit). |
| `get_dashboard()` | `dict` | Summary metadata (state, size, word count, fill %, top word lengths, ...) for every real puzzle owned by the user. |
| `get_puzzle_preview(name)` | `dict` | Scaled-down SVG thumbnail and summary heading, used by the chooser dialogs. |

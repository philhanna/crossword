# CompareUseCases

[All use cases](../usecases.md)

- **Source:** [compare_use_cases.py](../../../crossword/usecases/compare_use_cases.py)
- **Injected ports:** `PersistencePort`, `ImportUseCases`

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

Compares two puzzles. `compare_puzzles` needs the same size and black squares;
`unsaved_changes` does not. Design:
[compare_puzzles.md](../../dev/compare_puzzles.md).

| Method | Returns | Description |
|---|---|---|
| [`compare_puzzles(first, second)`](compare_puzzles.md) | `list[str]` | Only the changed lines (`-` first puzzle, `+` second, each `-` line immediately followed by its `+` line; no context or headers) for the title, Across words/clues and Down words/clues. `first` and `second` are `PuzzleSource` values (database name, optionally `NAME@N` for a saved version, or import file). Raises `PuzzleCompareError` if a puzzle can't be loaded, or the sizes or black squares differ. |
| [`list_versions(name)`](list_versions.md) | `list[dict]` | The saved versions of a database puzzle that kept a content snapshot, oldest first, as `{number, back, id, state, comment, changed_at}`. `number` counts from 1; `back` is 0 for the newest, -1 for the one before. Raises `PuzzleCompareError` if the puzzle isn't found. |
| [`unsaved_changes(saved_name, working_name)`](unsaved_changes.md) | `dict` | What saving a working copy over its saved puzzle would change: `summary` (plain-English sentences) and `changes` (`-` / `+` lines: size, title, black squares, circles and words). Raises `PuzzleCompareError` if either puzzle can't be loaded. |

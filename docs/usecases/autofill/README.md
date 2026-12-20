# AutofillUseCases

[All use cases](../usecases.md)

- **Source:** [autofill_use_cases.py](../../../crossword/usecases/autofill_use_cases.py)
- **Injected ports:** `WordListPort`

Fills a puzzle's incomplete words from the word list. Not user-scoped: it works
on a `Puzzle` already in memory. `PuzzleUseCases.autofill` calls it and saves
the result. Design: [autofill.md](../../dev/autofill.md) and
[autofill_area.md](../../dev/autofill_area.md).

| Method | Returns | Description |
|---|---|---|
| [`autofill(puzzle, time_limit=DEFAULT_TIME_LIMIT, seed=None, area=None, min_score=None)`](autofill.md) | `AutofillResult` | Search for a fill of every incomplete word, or only those with a blank square inside `area`. Does not save. `min_score` overrides the default minimum word score for this call. On failure the result carries a readable `message`. |

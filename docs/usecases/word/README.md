# WordUseCases

[All use cases](../usecases.md)

- **Source:** [word_use_cases.py](../../../crossword/usecases/word_use_cases.py)
- **Injected ports:** `WordListPort`

Word-list lookups, pattern-based suggestions, and crossing-letter constraint
analysis. Not user-scoped — the dictionary is shared.

| Method | Returns | Description |
|---|---|---|
| [`get_suggestions(pattern, exclude_words=None, length=None, min_score=None)`](get_suggestions.md) | `list[str]` | Words matching a `?`/regex pattern, excluding duplicates/near-duplicates of `exclude_words`. `min_score` works as in `get_ranked_suggestions`. |
| [`get_all_words()`](get_all_words.md) | `list[str]` | Every word in the dictionary. |
| [`get_word_constraints(word, input_pattern=None, cache=None)`](get_word_constraints.md) | `dict` | Per-position letter constraints for a word, derived from what its crossing words allow. |
| [`get_ranked_suggestions(word, input_pattern=None, min_score=None)`](get_ranked_suggestions.md) | `list[dict]` | Candidates for a word's slot, best first (`[{word, score, quality}, ...]`). `quality` is the word's score in the word list (`None` if it has none, counted as 50 when sorting) and breaks ties; `score` is the crossing-viability score and is compared first. `min_score` leaves out scored words below it (default: the `min_word_score` setting). See [word_scores.md](../../dev/word_scores.md). |
| [`get_candidate_count(word, cache=None)`](get_candidate_count.md) | `int` | Number of dictionary words satisfying a word's current crossing constraints. |
| [`get_other_complete_words(word)`](get_other_complete_words.md) | `list[str]` | Text of every other complete word in the same puzzle (helper, used for duplicate exclusion). |

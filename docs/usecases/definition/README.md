# DefinitionUseCases

[All use cases](../usecases.md)

- **Source:** [definition_use_cases.py](../../../crossword/usecases/definition_use_cases.py)
- **Injected ports:** `DefinitionProviderPort`, optionally `SummaryProviderPort`

Looks up dictionary definitions, and a Wikipedia summary, for a word (used by the word editor's
definition lookup, separate from `WordListPort`'s pattern matching). Not user-scoped.

| Method | Returns | Description |
|---|---|---|
| [`lookup(word)`](lookup.md) | `dict` | Definitions grouped by part of speech, plus a summary: `{word, entries: [{part_of_speech, definitions: [{text, example}]}], summary: {title, text, url} or None, definitions_failed}`. Raises `DefinitionNotFound` if neither source has the word. |

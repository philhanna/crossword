# DefinitionUseCases

[All use cases](../usecases.md)

- **Source:** [definition_use_cases.py](../../../crossword/usecases/definition_use_cases.py)
- **Injected ports:** `DefinitionProviderPort`

Looks up dictionary definitions for a word (used by the word editor's
definition lookup, separate from `WordListPort`'s pattern matching). Not user-scoped.

| Method | Returns | Description |
|---|---|---|
| [`lookup(word)`](lookup.md) | `dict` | Definitions grouped by part of speech: `{word, entries: [{part_of_speech, definitions: [{text, example}]}]}`. Raises `DefinitionNotFound` if the word isn't found. |

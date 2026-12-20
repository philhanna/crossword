# Use Cases

The application layer (`crossword/usecases/`) implements business logic by
coordinating domain models (`Grid`, `Puzzle`, `Word`) and ports. It has no
framework or HTTP dependencies. Each use-case class takes its ports via
constructor injection; all are instantiated once in `crossword/wiring/__init__.py`
and handed to the HTTP handlers. See [endpoints.md](../dev/endpoints.md) for the
HTTP routes that call into these use cases.

| Class | File | Injected ports |
|---|---|---|
| [PuzzleUseCases](puzzle/README.md) | `puzzle_use_cases.py` | `PersistencePort`, optionally `word_uc` (`WordUseCases`), `grid_generator`, `autofill_uc` (`AutofillUseCases`) |
| [WordUseCases](word/README.md) | `word_use_cases.py` | `WordListPort` |
| [ExportUseCases](export/README.md) | `export_use_cases.py` | `PersistencePort` + one export adapter per format |
| [ImportUseCases](import/README.md) | `import_use_cases.py` | `PersistencePort` + one import adapter per format |
| [CompareUseCases](compare/README.md) | `compare_use_cases.py` | `PersistencePort`, `ImportUseCases` |
| [DefinitionUseCases](definition/README.md) | `definition_use_cases.py` | `DefinitionProviderPort`, optionally `SummaryProviderPort` |
| [AutofillUseCases](autofill/README.md) | `autofill_use_cases.py` | `WordListPort` |
| [AttachmentUseCases](attachment/README.md) | `attachment_use_cases.py` | `PersistencePort`, `FilePort` |

Unless its page says otherwise, every method takes `user_id` as its first argument (persistence and
ownership are scoped per user).

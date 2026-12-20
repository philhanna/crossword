# ImportUseCases

[All use cases](../usecases.md)

- **Source:** [import_use_cases.py](../../../crossword/usecases/import_use_cases.py)
- **Injected ports:** `PersistencePort` + one import adapter per format

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

Parses external file content into a new `Puzzle` and saves it under a fresh
name. Each method validates the name is new before parsing.

| Method | Content type | Description |
|---|---|---|
| [`import_puzzle_from_acrosslite(name, content)`](import_puzzle_from_acrosslite.md) | `str` | AcrossLite `.txt` format. |
| [`import_puzzle_from_xd(name, content)`](import_puzzle_from_xd.md) | `str` | `.xd` format. |
| [`import_puzzle_from_ipuz(name, content)`](import_puzzle_from_ipuz.md) | `str` | ipuz JSON format. |
| [`import_puzzle_from_ccxml(name, content)`](import_puzzle_from_ccxml.md) | `str` | Crossword Compiler `.xml` format. |
| [`import_puzzle_from_puz(name, content)`](import_puzzle_from_puz.md) | `bytes` | AcrossLite binary `.puz` format. |
| [`read_puzzle_from_file(path)`](read_puzzle_from_file.md) | `Puzzle` | Reads a file into memory without saving it; takes no `user_id`. The format comes from the extension (`.txt`, `.puz`, `.ipuz`, `.xd`, `.xml`). |

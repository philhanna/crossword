# ExportUseCases

[All use cases](../usecases.md)

- **Source:** [export_use_cases.py](../../../crossword/usecases/export_use_cases.py)
- **Injected ports:** `PersistencePort` + one export adapter per format

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

Renders a saved puzzle to an external file format. Each method loads the
puzzle then delegates to the matching adapter.

| Method | Returns |
|---|---|
| [`export_puzzle_to_acrosslite(name)`](export_puzzle_to_acrosslite.md) | `str` |
| [`export_puzzle_to_xml(name)`](export_puzzle_to_xml.md) | `str` |
| [`export_puzzle_to_nytimes(name)`](export_puzzle_to_nytimes.md) | `bytes` |
| [`export_puzzle_to_solver_pdf(name)`](export_puzzle_to_solver_pdf.md) | `bytes` |
| [`export_puzzle_to_solved_pdf(name)`](export_puzzle_to_solved_pdf.md) | `bytes` |
| [`export_puzzle_to_puz(name)`](export_puzzle_to_puz.md) | `bytes` |
| [`export_puzzle_to_xd(name)`](export_puzzle_to_xd.md) | `str` |
| [`export_puzzle_to_ipuz(name)`](export_puzzle_to_ipuz.md) | `str` |

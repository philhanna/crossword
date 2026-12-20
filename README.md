# Crossword Composer

A web-based application for creating and editing crossword puzzles.

## Table of contents
- [Requirements](#requirements)
- [Setup](#setup)
- [Configuration](https://github.com/philhanna/crossword/wiki/Configuration)
- [Running the server](https://github.com/philhanna/crossword/wiki/Running-The-Server)
- [Using the application](#using-the-application)
- [Architecture](#architecture)
- [Running the tests](#running-the-tests)
- [Tools](#tools)
- [References](#references)

## Requirements

- Python 3.10 or greater
- git
- The Python packages listed in [`pyproject.toml`](pyproject.toml), installed with `pip install -e .`

## Setup

See installation and setup instructions at
[Installation](https://github.com/philhanna/crossword/wiki/Installation)

For a quick local sample setup, copy [`samples/config.yaml`](samples/config.yaml)
to your user config location:

- Linux: `~/.config/crossword/config.yaml`
- macOS: `~/Library/Application Support/crossword/config.yaml`
- Windows: `%APPDATA%\crossword\config.yaml`

The sample config is prewired to the bundled sample files:

- `dbfile: samples/crossword.db`
- `xdfile: samples/sample_grids.db`
- `word_file: samples/words.txt`

## Configuration

See [Configuration](https://github.com/philhanna/crossword/wiki/Configuration) in the wiki.

## Running the server

See [Running the Server](https://github.com/philhanna/crossword/wiki/Running-The-Server) in the wiki.

From the repository root you can also start the app directly with:

- Linux/macOS: `./run_server`
- Windows: `run_server.bat`
- Any platform with Python on `PATH`: `python -m crossword.http_server`

The API documents itself while the server is running: a browsable reference is
at `/docs` and the OpenAPI document at `/openapi.json`.

## Using the application

Open a browser and go to the host and port configured in config.yaml (e.g. **http://localhost:5000**).

The app runs in single-user mode. There is no login screen; puzzle actions use the built-in local user.

The application is a single-page app with a dashboard plus one merged construction editor:

### Dashboard
Starting view, and the place you return to with the **Dashboard** button in the top bar.
It shows four summary cards — in progress, completed, submitted and archived — over a
sortable table of every puzzle you own, with tabs to filter by lifecycle state.
Right-click a puzzle to show its save history, from which any earlier version can be
reopened.

### Merged editor
Create the grid and fill the puzzle in one editor, switching modes as needed.

- **Grid mode:** edit black cells, rotate the grid, generate a random grid, inspect stats, and use mode-local undo/redo.
- **Puzzle mode:** fill answers and clues, set the title, inspect stats, and use mode-local undo/redo.
- **Autofill** (Puzzle mode) fills the incomplete words from the word list, either across the whole puzzle or in an area you drag out on the grid.
- **Fill order** (Puzzle mode) ranks the words that are good candidates to fill next.
- **Permute** (Puzzle mode) swaps two locked words of the same direction and length: drag one onto the other.
- Shift-click a white square in Puzzle mode to circle it.
- The **Files** tab attaches files to a saved puzzle. They are kept in the database with their earlier versions, and can be checked out to disk and checked back in. Files must be inside your home folder and not hidden.
- New puzzles are created without a name; you are prompted for a name only when you first save.
- New puzzles begin in Grid mode.
- Existing puzzles reopen in the last mode used for that puzzle.
- Clicking a cell in Grid mode toggles it black/white. The grid is kept symmetric automatically.
- Click a cell or clue to select a word.
- The word editor panel offers **Suggest** (word suggestions), **Constraints** (pattern matching), and **Definitions**.
- Definitions include a Wikipedia summary when there is a matching article; set `wikipedia_summary` to `off` to hide it.
- The statistics panel is shared across both modes.
- The top app bar shows the current puzzle and updates immediately after **Save as**.
- If `theme_color` is set in config, the app derives the app bar, primary accent, and sidebar colors from that base color.

### Import
Available from the dashboard via the **Import** menu. Each entry prompts for a file and
creates a new puzzle from it, which then opens in the editor:

| Format | Description |
|--------|-------------|
| AcrossLite binary (.puz) | Across Lite binary puzzle file |
| AcrossLite text (.txt) | Across Lite text format |
| ipuz (.ipuz, .json) | ipuz interchange format |
| xword xd (.xd) | xd plain-text format |
| Crossword Compiler (.xml) | Crossword Compiler XML |

### Export
Available from anywhere via the **Export** menu:

| Format | Description |
|--------|-------------|
| AcrossLite binary (.puz) | Across Lite binary puzzle file |
| AcrossLite text (.txt) | Across Lite text export |
| ipuz (.ipuz) | ipuz interchange format |
| xword xd (.xd) | xd plain-text format |
| Crossword Compiler (.xml) | XML export |
| New York Times (.pdf) | NYT submission PDF |
| Solver PDF (.pdf) | Empty grid plus compact clue list for solving/printing |
| Solution PDF (.pdf) | Filled-in grid plus clue list for answer-key printing |

### Working copy pattern
All edits target an invisible working copy (`__wc__<name>__<uuid8>`). Choosing **Save** commits
the working copy back to the named puzzle. Choosing **Close** without saving
discards it. This means every keystroke is auto-persisted without overwriting the
last saved version until you explicitly save.

## Architecture

The backend follows a **Hexagonal (Ports & Adapters)** design:

| Layer | Modules |
|-------|---------|
| Domain | `grid`, `puzzle`, `word` — pure Python, no framework deps |
| Ports | `persistence`, `word_list`, `export`, `import`, `definition`, `summary_provider`, `grid_generator`, `file` |
| Adapters | `sqlite_persistence`, `flat_file_word_list`, `local_file`, `random_grid_generator`, `xd_grid_generator`, `settings`, one export adapter per format (Across Lite text and binary, Crossword Compiler XML, ipuz, xd, NYTimes PDF, solver PDF, solved PDF; the last two share `clue_sheet_pdf`), one import adapter per format (Across Lite text and binary, Crossword Compiler XML, ipuz, xd), two definition providers (Dictionary API, Wiktionary), and `wikipedia_api_summary` |
| Use Cases | `PuzzleUseCases`, `WordUseCases`, `ExportUseCases`, `ImportUseCases`, `CompareUseCases`, `DefinitionUseCases`, `AutofillUseCases`, `AttachmentUseCases` |
| HTTP Server | FastAPI app served by uvicorn, wired in `crossword/wiring/` |
| Frontend | Single `index.html` + six stylesheets in `static/css/` + plain-JavaScript ES modules in `static/js/` (`core/`, `ui/`, `dashboard/`, `editor/`, `puzzle-file/`, `settings/`, `svg/`), started by `main.js`; no build step |

Routes are listed in [docs/dev/endpoints.md](docs/dev/endpoints.md) and the use-case
methods behind them in [docs/usecases/usecases.md](docs/usecases/usecases.md). The frontend's
modules, and how to add a menu item, side panel or import format, are described in
[docs/dev/frontend.md](docs/dev/frontend.md).

## Running the tests

```
pip install -e .
playwright install chromium   # once: the browser the frontend tests drive
pytest crossword/tests/
```

The tests in `crossword/tests/frontend/` click through the app in a real
browser; see [docs/dev/frontend.md](docs/dev/frontend.md#tests).

## Tools

### User

| Script | Description |
|--------|-------------|
| `tools/user/clear_work_files.py` | Remove leftover working-copy (`__wc__`) and new-puzzle (`__new__`) rows from the database |
| `tools/user/compare_puzzles.py` | Compare two puzzles (database names, saved versions as `NAME@N`, or import files) and print the lines that differ; `--history NAME` lists a puzzle's versions |
| `tools/user/get_theme_words.py` | Print a puzzle's theme (locked) words with their lengths and clues |
| `tools/user/xd_to_solution_pdf.py` | Make a solution PDF (filled grid and clues) from an `.xd` file, without using the database |
| `tools/user/search_puzzles.py` | Search every puzzle's words and clues with a regular expression |
| `tools/user/grid_generator.py` | Generate a random valid grid and print it to stdout |

The old command-line export and import scripts were removed; use the **Import** and
**Export** menus in the app instead.

### Dev

| Script | Description |
|--------|-------------|
| `tools/dev/gen_endpoints_doc.py` | Regenerate `docs/dev/endpoints.md`, and the wiki's copy `docs/dev/endpoints-wiki.md`, from live route registrations |
| `tools/dev/import_grid.py` | Bulk-import `.xd` puzzle files as blank grids (reads paths from stdin) |
| `tools/dev/impgrid.py` | Import a puzzle from an old `grids.db` into the main database |
| `tools/dev/migrate_puzzle_state.py` | One-off migration: rebuild the database with lifecycle state as columns on `puzzles` |
| `tools/dev/migrate_puzzle_state_history.py` | One-off migration: replace those columns with a `puzzle_state_history` table |
| `tools/dev/migrate_puzzle_save_comments.py` | One-off migration: add `comment` to `puzzle_state_history` |
| `tools/dev/migrate_puzzle_content_snapshots.py` | One-off migration: add `content` to `puzzle_state_history` |

Each migration reads the existing database read-only and writes a brand-new file.

## References

- [GitHub repository](https://github.com/philhanna/crossword)
- [User guide (GitHub wiki)](https://github.com/philhanna/crossword/wiki)

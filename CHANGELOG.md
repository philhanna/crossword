# Change Log
All notable changes to this project will be documented in this file.
 
This project adheres to [Semantic Versioning],
and the format is based on [Keep a Changelog].

## [6.12.0] - 2026-12-20

### Changed

- Save and Save As describe what has changed in plain English, with the literal
  differences behind a "Show details" toggle

## [6.11.1] - 2026-12-20

### Fixed

- The change-state dialog defaults to today's local date, not the date in GMT,
  which in the evening west of Greenwich is tomorrow

## [6.11.0] - 2026-12-20

### Added

- Save and Save As show what has changed since the last saved version, above
  the "What changed?" field

### Changed

- The default autofill time limit is now 15 seconds

### Fixed

- A version restored from history can be saved without editing it first
- Suggest no longer reports "No matches found" when every word that fits is
  scored below `min_word_score`; those words are now listed (#253)

## [6.10.0] - 2026-12-20

### Added

- Autofill can override the minimum word score for the session, from a new
  Minimum score item on the Autofill menu. A fill that fails for want of
  words offers to retry with a lower minimum
- The autofill endpoint accepts an optional `min_score`, and `/api/config`
  reports the configured default

## [6.9.2] - 2026-12-20

### Changed

- Clear has moved from the Puzzle-mode toolbar to the Puzzle menu
- The Delete button has been removed from the Puzzle-mode toolbar. Delete
  remains on the Puzzle menu

### Fixed

- Links broken by moving the design documents under `docs/dev/`

## [6.9.1] - 2026-12-19

### Changed

- The README and use case pages describe the Wikipedia summary in word
  definitions

## [6.9.0] - 2026-12-19

### Added

- Word definitions now include a Wikipedia summary and link. The
  `wikipedia_summary` setting turns this on (default) or off

### Fixed

- The Wiktionary lookup tries several capitalizations, so names such as Yoda
  and Obama are found

## [6.8.0] - 2026-12-19

### Added

- Puzzle attachments: link files to a puzzle from the new Files tab. Every
  changed version is kept in the database, files can be checked out, checked
  in and restored, and they are synced when a puzzle is opened, saved or
  closed (#252)
- `tools/user/xd_to_solution_pdf.py` makes a solution PDF from an `.xd` file
- A use case page for every use case method, under `docs/usecases/`

### Changed

- The `crossword.use_cases` package is now `crossword.usecases`
- Deleting a puzzle warns that its attachments and their stored versions are
  deleted too
- The use case reference is split into one page per class

## [6.7.2] - 2026-12-18

### Fixed

- The candidate count in the Fill Order panel now matches the Suggest list:
  it leaves out words below the minimum score and duplicates of words
  already in the puzzle

### Changed

- Fill Order candidate counting is faster

## [6.7.1] - 2026-12-18

### Fixed

- Autofill, including Selected area, did nothing while the word editor was
  open; it now closes the word editor first

## [6.7.0] - 2026-12-18

### Changed

- `min_word_score` is now a default applied when words are suggested or
  autofilled, instead of removing words when the list is loaded
- Suggestions are ranked by crossing fit first, then word quality
- Autofill says why it did nothing: the button is disabled while the word
  editor is open, and a whole-puzzle autofill with no blanks reports
  "There is nothing to fill."

## [6.6.0] - 2026-12-11

### Added

- Autofill a selected area: the Autofill button now offers Whole puzzle or
  Selected area; drag a rectangle, then Fill, and Try again for a different fill
- Word scores: each line of the word list may carry a score (the first number
  after the word); `#` starts a comment
- `min_word_score` setting leaves out scored words below it
- Word editor suggestions show and sort by each word's score
- Autofill tries higher-scoring words first, and its failure messages suggest
  a lower minimum score when one is set
- Design documents for area autofill and word scores

### Changed

- The word list loader now reads lower-case words, which it used to skip
- A new autofill now empties the redo list, so a later Redo cannot undo it

## [6.5.3] - 2026-12-09

### Changed

- Refactored the solver and solved PDF exporters to share one layout
- Moved the puzzle API response into its own module
- Moved clue clearing, history clearing and longest-word counts from the
  puzzle use cases into the `Puzzle` class

### Fixed

- Word-list wiring test used lowercase words, which the loader skips

## [6.5.1] - 2026-12-09

### Changed

- Version numbers in the changelog now link to GitHub comparisons

## [6.5.0] - 2026-11-24

### Added

- Autofill: fill incomplete words from the word list
- Design document for autofill

### Changed

- Word-list loading reads only the leading uppercase letters of each line

## [6.4.1] - 2026-11-17

### Changed

- Added type hints throughout `Puzzle`
- Documented that `Puzzle.get_cell` and `set_cell` coordinates are 1-based
- Frontend tests now start the app server once per session, not once per test

## [6.4.0] - 2026-11-17

### Added

- `search_puzzles` tool to regex-search the words and clues of puzzles

## [6.3.1] - 2026-11-16

### Changed

- `compare_puzzles` now shows each changed line's old (`-`) and new (`+`)
  values together, instead of all deletes followed by all adds
- `compare_puzzles` word numbers now include the direction, e.g. `1A` or `2D`

## [6.3.0] - 2026-11-16

### Added

- `compare_puzzles` can compare earlier saved versions of a database puzzle,
  written `NAME@N` (1 is the oldest, 0 the newest, -1 the one before it)
- `compare_puzzles --history NAME` lists a puzzle's saved versions, newest first

### Changed

- `compare_puzzles` now prints only the lines that differ, with no context
  lines or headers
- README and `usecases.md` now list `CompareUseCases`

## [6.2.0] - 2026-11-16

### Added

- Permute: swap two locked words by drag and drop
- `compare_puzzles` tool and `CompareUseCases` for comparing two puzzles
- `get_theme_words` output now starts with the puzzle title
- Design documents for swapping words and for comparing puzzles

### Changed

- A puzzle title can now be set to blank

## [6.1.4] - 2026-10-26

### Added

- `grid_generator.py`, a standalone script that makes a random 15x15
  grid with at most 74 words and saves it as a PDF named after the
  current date and time (`yyyymmddhhmmss.pdf`). It needs only Python
  itself, with no other packages and none of this project's code

## [6.1.3] - 2026-10-24

### Fixed

- A database error is no longer reported as "Puzzle not found". If the
  database can't be read or written (for example, the file was moved while
  the app was running), the real error is shown and logged
- Renaming a puzzle to a name that is already taken now says so, instead
  of reporting that the original puzzle was not found
- The app now refuses to start on a database that hasn't been migrated to
  the current schema, and names the migration tool to run. Before, it
  opened such a database and every puzzle silently lost its state

## [6.1.2] - 2026-10-17

### Changed

- The Circle button is gone from the Puzzle-mode toolbar. Shift+click a
  square to circle or un-circle it

### Fixed

- Circles in the PDF exports no longer run into the word numbers. They are
  a little smaller and sit slightly below and right of centre, and the PDF
  word numbers are a little smaller (7pt instead of 8pt)

## [6.1.1] - 2026-10-14

### Fixed

- Grid letters no longer run into the word numbers. They sit slightly
  below centre on screen and in the PDF exports, and the PDF letters are a
  little smaller (13pt instead of 16pt)

## [6.1.0] - 2026-10-14

### Added

- Squares can be circled. In Puzzle mode, Shift+click a square or use the
  Circle button to circle or un-circle it; Grid mode shows circles but
  cannot change them. Circles are undoable, saved with the puzzle, drawn in
  the editor, dashboard thumbnails and all three PDF exports, and carried
  through .puz export and import
- Puzzle > Delete in the editor deletes the open puzzle after confirming,
  instead of showing the chooser. It is disabled while the word editor is
  open

### Fixed

- Letters in the grid are centred in their squares, on screen and in the
  PDF exports, so they line up with circles

## [6.0.0] - 2026-10-14

### Changed

- The frontend is restructured into ES modules under `frontend/static/js/`
  (`core/`, `ui/`, `dashboard/`, `editor/`, `puzzle-file/`, `settings/`,
  `svg/`), started by `main.js`. Clicks are wired with `data-action` instead
  of inline `onclick` attributes, dialogs return promises, and each piece of
  state has one owning module. The screens look and behave as before. See
  `docs/dev/frontend.md`
- W3.CSS is no longer loaded from w3schools.com; the app's own
  `controls.css` replaces it, and `style.css` is split into six stylesheets
- All five Import menu items are now available only from the dashboard
  (ipuz and Crossword Compiler used to stay enabled in the editor)
- Error messages from the server are worded the same way everywhere:
  "what failed: the server's reason"
- The server sends `Cache-Control: no-cache` for the frontend's scripts and
  stylesheets, so a stale cached copy is never mixed with fresh ones
- `pytest-playwright` is now a dependency; run `playwright install chromium`
  once before running the tests

### Added

- End-to-end browser tests in `crossword/tests/frontend/` that click
  through the dashboard, editor, menus, import/export and settings
- `docs/dev/frontend.md`, describing the frontend's modules and how to
  extend them

### Fixed

- A clue typed in the word editor and then cancelled with Escape is no
  longer saved with the next edit
- Renaming a puzzle to a name already in use now says the name is taken,
  instead of showing a garbled message and doing nothing

## [5.10.1] - 2026-10-13

### Fixed

- Entering a word is now rejected when it completes a crossing word that
  duplicates another word in the puzzle, or is its plural (e.g. SINS when SIN
  is already used)
- Puzzle validation now reports plural pairs as duplicates, not just exact
  repeats
- Clicking the puzzle title to edit it works again after using the word
  editor

## [5.10.0] - 2026-10-12

### Added

- New `tools/user/get_theme_words.py` prints a puzzle's theme (locked) words,
  each with its length and clue
- Design plans for circled squares (`docs/circle.md`) and for even-sized and
  asymmetric grids (`docs/evensize.md`)

### Fixed

- Pressing Apply in the word editor when there is exactly one suggestion now
  applies that suggestion

## [5.9.0] - 2026-10-09

### Added

- New Puzzle can now generate a random grid that matches the theme word
  lengths. Theme words are placed in symmetric rows in the order given, and
  no other entry clashes with the theme lengths. Themed grids may use up to
  25% black cells
- When no sample grid in the xd database matches the size or theme, New
  Puzzle falls back to generating a random grid instead of failing

### Changed

- Clues are cleared when their word's letters change so they no longer match
- The clue list keeps its scroll position when it redraws

## [5.8.2] - 2026-10-01

### Fixed

- Words in the word editor's suggestion list showed up blank on systems where
  the Courier font resolves to a Type 1 font, which browsers no longer render.
  The list now uses the app's monospace font

## [5.8.1] - 2026-09-29

### Changed

- When the clue list opens, the first word without a clue is scrolled into
  the top third of the list instead of just barely into view

## [5.8.0] - 2026-09-29

### Changed

- The Clues tab lists each word as a three-column table: number, word, and
  clue. Unfilled squares in the word show as `.`, and long clues wrap instead
  of being cut off
- Words and clues are edited straight from the clue list, replacing the
  per-row "edit" link: clicking a word's number or letters opens the word
  editor, and clicking its clue edits the clue in place (Enter or clicking
  away saves, Escape cancels). A word must be completely filled in before it
  can be given a clue

## [5.7.0] - 2026-09-21

### Changed

- The HTTP server is now a FastAPI application served by uvicorn, replacing the
  hand-rolled `BaseHTTPRequestHandler` server and its regex router. All 51
  routes and their responses are preserved, errors still reach the frontend as
  `{"error": "..."}`, and `python -m crossword.http_server` still starts it
- The wiki's API reference is generated rather than hand-derived:
  `gen_endpoints_doc.py` now also writes `docs/dev/endpoints-wiki.md`, with
  absolute GitHub handler links, to be copied over the wiki page whole
- The Settings panel now warns that changing `author_name`, `author_address` or
  `author_email` requires a server restart; they are read into the export
  adapters at startup, so exports kept the old author with no explanation

### Added

- A `sync-docs` skill that regenerates the endpoint reference, checks every code
  link in `README.md` and `docs/`, and reconciles the reference docs against the
  code. Running it repaired fifteen stale links and anchors and brought the
  README's tool list, export formats and architecture table up to date
- The dashboard's Archived tab shows each puzzle's publisher, taken from its
  most recent `submitted` state-history row

### Removed

- `tools/dev/swagger.py`, a hand-maintained OpenAPI spec that the server now
  publishes itself at `/openapi.json` and `/docs`
- The `python-dotenv` dependency

## [5.6.5] - 2026-09-10

### Removed

- `GET /api/words/validate` and `GET /api/words/all`, with the `validate_word`
  use case behind them. Nothing called either one, and validating a single word
  meant loading the whole dictionary into memory

### Added

- `crossword.service`, a systemd unit for running the server as a service

## [5.6.4] - 2026-09-10

### Fixed

- Saving a puzzle with no unsaved changes is now a true no-op: no "What
  changed?" prompt, and no failed save call behind it
- The API reports failures with real HTTP status codes instead of sending
  every error with status 200

### Changed

- The server handles requests concurrently, so a definition lookup or a PDF
  export no longer blocks every other request, including static files
- Invalid input now reports 400 rather than 500 in the handlers that
  previously left it unmapped

### Added

- `docs/dev/usecases.md`, a method-by-method reference for the use-case layer

### Reverted

- Reverted "Allow mouse wheel to page through word editor suggestions"

## [5.6.3] - 2026-08-26

### Changed

- Renamed the "Solved PDF" export menu item and success message to "Solution PDF"

### Reverted

- Reverted "Scroll word editor suggestions one line at a time" — word editor
  suggestions page five at a time again (mouse wheel still pages through them)

## [5.6.2] - 2026-08-06

### Changed

- Hide the restore button on the current history row
- Allow the mouse wheel to page through word editor suggestions
- Scroll word editor suggestions one line at a time

## [5.6.1] - 2026-08-04

### Fixed

- Show history dialog now closes automatically when a version is restored
- Sorted the show history dialog by date
- Set explicit widths for the history dialog's Details and Comment columns,
  and widened the Details column so it dismisses before restoring

## [5.6.0] - 2026-08-02

### Added

- Regex search in the word editor: the Answer field's typing behavior now
  depends on the content itself (plausible draft answer vs. search
  pattern) rather than being tied to the "Constrained" checkbox, so a
  regex can be typed regardless of which search algorithm is selected.
  The plain suggestion search (`/api/words/suggestions`) now accepts a
  length to scope matching so unbounded regexes can't match words longer
  than the puzzle slot; the ranked/crossing search applies a regex-looking
  pattern as a filter on top of its crossing-derived, ranked candidates
  (see `docs/dev/word_editor_regex_search.md`)

## [5.5.1] - 2026-08-01

### Fixed

- PDF export filenames now correctly use the puzzle name instead of a generic name

## [5.5.0] - 2026-07-31

### Added

- Required save comment: Save and Save As now prompt for a non-empty
  comment describing what changed; it's stored on the puzzle's history row
  and shown as a new column in the dashboard's "Show history" popup (see
  `docs/dev/puzzle_save_comments.md`)

## [5.4.0] - 2026-07-31

### Added

- Duplicate-word check: the word editor and direct grid typing now reject
  a word that duplicates, or is a plain plural of, another complete word
  already in the puzzle; the same check filters both suggestion-list
  endpoints so a conflicting word is never offered in the first place
  (see `docs/dev/no_duplicate_words.md`)
- Puzzle content snapshots: a full copy of the puzzle (grid, fill, clues)
  is now saved on every save, not just state changes, so an earlier
  version — e.g. what was actually submitted to a publisher — can always
  be recovered even after later edits; "Restore" button added to the
  puzzle history popup (see `docs/dev/puzzle_content_snapshots.md`)

## [5.3.2] - 2026-07-30

### Fixed

- `_auto_set_state_on_save` no longer silently demotes a puzzle's state
  after it has been submitted/published/archived; those states are
  user-owned and only autosave's ladder detection (draft/filled/finished)
  should stay hands-off once past them

## [5.3.0] - 2026-07-26

### Added

- `puzzle_state_history` table replacing the old state/publisher/
  date_submitted/date_published columns on the puzzles table; current
  state is derived from the latest history row
- Migration tool to rebuild an existing column-schema database into
  the new puzzle_state_history shape
- Context menu to show puzzle history in the puzzle editor

### Fixed

- Fix for issue #246

## [5.2.0] - 2026-07-15

### Added

- WiktionaryAPIDefinition adapter for word definitions, using Wikimedia's
  Wiktionary REST API
- `definition_provider` setting to choose between the Wiktionary and
  dictionaryapi.dev definition providers

### Changed

- Puzzle export downloads now use the server-provided filename
- "Clear" action includes the currently selected word

## [5.1.0] - 2026-06-26

### Added

- Word locking in the puzzle editor: locked words' letters survive direct
  edits, crossing-word edits, and undo/redo; locking/unlocking is itself
  undoable
- Bulk "Clear" action that blanks every unlocked word's text and clue as a
  single undo entry

### Changed

- Grid Mode is unreachable while any word is locked
- Reordered puzzle editor toolbar buttons and adjusted locked-word cell color
- Moved the "all" button to the beginning of the button row

## [5.0.0] - 2026-06-09

### Added

- Dashboard view for browsing puzzles by state
- `% Complete` column on the dashboard draft/all tabs
- Puzzle state label in the puzzle editor app bar
- Delete button on the puzzle editor action bar

### Changed

- Clear clues for incomplete words
- CSS adjustments

[Semantic Versioning]: https://semver.org/
[Keep a Changelog]: https://keepachangelog.com/
[6.12.0]: https://github.com/philhanna/crossword/compare/6.11.1...6.12.0
[6.11.1]: https://github.com/philhanna/crossword/compare/6.11.0...6.11.1
[6.11.0]: https://github.com/philhanna/crossword/compare/6.10.0...6.11.0
[6.10.0]: https://github.com/philhanna/crossword/compare/6.9.2...6.10.0
[6.9.2]: https://github.com/philhanna/crossword/compare/6.9.1...6.9.2
[6.9.1]: https://github.com/philhanna/crossword/compare/6.9.0...6.9.1
[6.9.0]: https://github.com/philhanna/crossword/compare/6.8.0...6.9.0
[6.8.0]: https://github.com/philhanna/crossword/compare/6.7.2...6.8.0
[6.7.2]: https://github.com/philhanna/crossword/compare/6.7.1...6.7.2
[6.7.1]: https://github.com/philhanna/crossword/compare/6.7.0...6.7.1
[6.7.0]: https://github.com/philhanna/crossword/compare/6.6.0...6.7.0
[6.6.0]: https://github.com/philhanna/crossword/compare/6.5.3...6.6.0
[6.5.3]: https://github.com/philhanna/crossword/compare/6.5.2...6.5.3
[6.5.1]: https://github.com/philhanna/crossword/compare/6.5.0...6.5.1
[6.5.0]: https://github.com/philhanna/crossword/compare/6.4.1...6.5.0
[6.4.1]: https://github.com/philhanna/crossword/compare/6.4.0...6.4.1
[6.4.0]: https://github.com/philhanna/crossword/compare/6.3.1...6.4.0
[6.3.1]: https://github.com/philhanna/crossword/compare/6.3.0...6.3.1
[6.3.0]: https://github.com/philhanna/crossword/compare/6.2.0...6.3.0
[6.2.0]: https://github.com/philhanna/crossword/compare/6.1.4...6.2.0
[6.1.4]: https://github.com/philhanna/crossword/compare/8e85df2...6.1.4
[6.1.3]: https://github.com/philhanna/crossword/compare/6.1.2...8e85df2
[6.1.2]: https://github.com/philhanna/crossword/compare/6.1.1...6.1.2
[6.1.1]: https://github.com/philhanna/crossword/compare/6.1.0...6.1.1
[6.1.0]: https://github.com/philhanna/crossword/compare/6.0.0...6.1.0
[6.0.0]: https://github.com/philhanna/crossword/compare/5.10.1...6.0.0
[5.10.1]: https://github.com/philhanna/crossword/compare/5.10.0...5.10.1
[5.10.0]: https://github.com/philhanna/crossword/compare/5.9.0...5.10.0
[5.9.0]: https://github.com/philhanna/crossword/compare/5.8.2...5.9.0
[5.8.2]: https://github.com/philhanna/crossword/compare/5.8.1...5.8.2
[5.8.1]: https://github.com/philhanna/crossword/compare/5.8.0...5.8.1
[5.8.0]: https://github.com/philhanna/crossword/compare/5.7.0...5.8.0
[5.7.0]: https://github.com/philhanna/crossword/compare/5.6.5...5.7.0
[5.6.5]: https://github.com/philhanna/crossword/compare/5.6.4...5.6.5
[5.6.4]: https://github.com/philhanna/crossword/compare/5.6.3...5.6.4
[5.6.3]: https://github.com/philhanna/crossword/compare/5.6.2...5.6.3
[5.6.2]: https://github.com/philhanna/crossword/compare/5.6.1...5.6.2
[5.6.1]: https://github.com/philhanna/crossword/compare/5.6.0...5.6.1
[5.6.0]: https://github.com/philhanna/crossword/compare/5.5.1...5.6.0
[5.5.1]: https://github.com/philhanna/crossword/compare/5.5.0...5.5.1
[5.5.0]: https://github.com/philhanna/crossword/compare/5.4.0...5.5.0
[5.4.0]: https://github.com/philhanna/crossword/compare/5.3.2...5.4.0
[5.3.2]: https://github.com/philhanna/crossword/compare/5.3.0...5.3.2
[5.3.0]: https://github.com/philhanna/crossword/compare/5.2.0...5.3.0
[5.2.0]: https://github.com/philhanna/crossword/compare/5.1.0...5.2.0
[5.1.0]: https://github.com/philhanna/crossword/compare/5.0.0...5.1.0
[5.0.0]: https://github.com/philhanna/crossword/compare/51203df...5.0.0

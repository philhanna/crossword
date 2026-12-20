# Puzzle attachments — design

This describes how to build what
[puzzle_attachments.md](puzzle_attachments.md) asks for. Codes such as S2 or
C5 refer to requirements in that document.

## The idea in brief

The database keeps the files, as a zipped copy of every changed version. A
file is written to disk when you check it out, and removed again when you
check it in. The server does the reading and writing. The browser only asks
it to.

```
  Database ── check out ──▶ file on disk ── check in ──▶ Database
                              │                          (file deleted)
                              └── sync on open, save, close ──▶ Database
```

## Database

Two new tables, added to `_ensure_schema_compatibility()` in
[sqlite_persistence_adapter.py](../../crossword/adapters/sqlite_persistence_adapter.py)
with `CREATE TABLE IF NOT EXISTS`. Existing databases gain them at the next
start.

```sql
CREATE TABLE IF NOT EXISTS puzzle_attachments (
    id          INTEGER PRIMARY KEY,
    puzzle_id   INTEGER NOT NULL REFERENCES puzzles(id) ON DELETE CASCADE,
    name        TEXT NOT NULL,
    path        TEXT NOT NULL,
    UNIQUE (puzzle_id, name)
);

CREATE TABLE IF NOT EXISTS puzzle_attachment_versions (
    id              INTEGER PRIMARY KEY,
    attachment_id   INTEGER NOT NULL
                        REFERENCES puzzle_attachments(id) ON DELETE CASCADE,
    content         BLOB NOT NULL,
    sha256          TEXT NOT NULL,
    size            INTEGER NOT NULL,
    stored_at       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_attachment_versions
    ON puzzle_attachment_versions(attachment_id, id DESC);
```

- The cascades handle removing an attachment and deleting a puzzle (C2, C3).
  The adapter already turns foreign keys on.
- Renaming a puzzle keeps its id, so attachments follow with no extra work
  (C4).
- `content` is a `.zip` with one entry, named after the file.
- `size` is the unzipped size, shown in the version list.

## Code layout

| New file | Contents |
|---|---|
| `crossword/domain/attachment.py` | `Attachment`: id, name, path |
| `crossword/domain/attachment_version.py` | `AttachmentVersion`: id, sha256, size, stored_at |
| `crossword/ports/file_port.py` | `FilePort`: resolve a path; read, write and delete a file |
| `crossword/adapters/local_file_adapter.py` | The real file system version of `FilePort` |
| `crossword/use_cases/attachment_use_cases.py` | `AttachmentUseCases` |
| `crossword/http_server/attachment_routes.py` | The routes below |
| `frontend/static/js/editor/attachments-panel.js` | The list and its buttons |

Attachment database methods are added to
[persistence_port.py](../../crossword/ports/persistence_port.py) and
implemented in the SQLite adapter. `AttachmentUseCases` is wired up in
[wiring/__init__.py](../../crossword/wiring/__init__.py) as `attachment_uc`.

Zipping and fingerprinting happen in the use case, using `zipfile` and
`hashlib` from the standard library. No new dependencies.

## Use cases

Every method takes `user_id` and the saved puzzle's name. A name starting with
`__` (a working copy or a never-saved puzzle) is refused (A6).

| Method | What it does |
|---|---|
| `attach(user_id, puzzle, path)` | Check the path and size, create the attachment and its first version |
| `list_attachments(user_id, puzzle)` | Return each attachment with its status. Changes nothing |
| `sync(user_id, puzzle)` | Store a new version of each checked-out file that changed. Return what happened to each |
| `check_in(user_id, puzzle, id)` | Store the file, then delete it from disk |
| `relink(user_id, puzzle, id, path)` | Set the new path and name, then sync that file if it is there |
| `remove(user_id, puzzle, id)` | Delete the attachment and its versions |
| `list_versions(user_id, puzzle, id)` | Newest first |
| `restore(user_id, puzzle, id, version_id, path, overwrite)` | Write a version to disk. With no version, the latest: this is check out |
| `copy_links(user_id, source, target)` | Give `target` the same links, each with its latest version |

### How sync works

For each attachment:

1. If there is no file at the path, it is checked in; do nothing. If there is
   one but it cannot be read, or is over 5 MB, report that and go on to the
   next one (S6).
2. Compute its SHA-256.
3. If it differs from the latest version's, zip it and store a new version.

The comparison and insert in step 3 happen in one adapter method,
`add_version_if_changed`, under the adapter's lock. Two browser tabs syncing at
once then cannot store the same content twice.

One failing file never stops the others (S5).

A sync can catch a file while an editor is still writing it. That may store a
partial version. The next sync stores the complete one, and nothing is lost
because all versions are kept.

### How check in works

1. Read the file, and store a new version if it differs from the latest.
2. Unzip the latest stored version and compare it with what was read.
3. Read the file again, in case an editor saved it meanwhile.
4. Only if all three match, delete the file. Otherwise report it and leave the
   file alone.

If the path is a link, the link is deleted and not the file it leads to.

### How check out and restore work

1. Unzip the version.
2. If the target file exists and differs, and `overwrite` is false, write
   nothing. Reply that confirmation is needed, and whether the current contents
   are stored (R3).
3. Otherwise write to a temporary file in the same folder, then rename it over
   the target. A failure part way leaves the old file intact.

A missing folder is reported as an error, not created.

## Routes

All under `/api/puzzles/{name}/attachments`.

| Method and path | Body | Result |
|---|---|---|
| `GET /` | | The attachments and their status |
| `POST /` | `{path}` | The new attachment |
| `POST /sync` | | Per file: stored, unchanged, checked in or unreadable |
| `POST /{id}/checkin` | | The updated attachment |
| `PUT /{id}/path` | `{path}` | The updated attachment |
| `DELETE /{id}` | | |
| `GET /{id}/versions` | | The versions, without their contents |
| `POST /{id}/restore` | `{version_id?, path?, overwrite?}` | Done, or confirmation needed |

Errors use the existing `{"error": "..."}` form: 404 for an unknown puzzle,
attachment or version, 409 for a duplicate name, 400 for a refused path or
size.

## When syncing happens

The browser calls `POST .../attachments/sync`. Keeping the trigger in one place
is what lets a Save with no changes still sync (S2).

| Moment | Where in [lifecycle.js](../../frontend/static/js/puzzle-file/lifecycle.js) |
|---|---|
| Open | `_openWorkingCopyInEditor`, which also covers restoring from history |
| Save | `do_puzzle_save`, before the "nothing changed" early return |
| Save As | `do_puzzle_save_as`, before the copy |
| Close | `do_puzzle_close`, before the working copy is deleted |
| On request | The **Sync now** button |

The calls go through one helper that catches its own errors and shows a
message, so a sync problem never blocks the action (S5). It does nothing for a
puzzle that has no name yet.

### Save As

The copy request gains an optional field, `attachments_from`, holding the
original puzzle's name. The server cannot rely on the source name, which is the
working copy's.

The route checks whether the target exists **before** copying. It calls
`copy_links` only if the target is new (C5, C6).

## Screen

A **Files** tab joins the right-hand sidebar in both Grid mode and Puzzle mode.

```
┌ Word │ Clues │ Files ──────────────────────┐
│ [Attach file…]                [Sync now]   │
│                                            │
│ theme-ideas.txt          Checked out       │
│   ~/Desktop/theme-ideas.txt                │
│   [Check in] [Versions] [Change path] […]  │
│                                            │
│ notes.txt                Stored            │
│   ~/Desktop/notes.txt                      │
│   [Check out] [Versions] [Change path] […] │
└────────────────────────────────────────────┘
```

- **Attach file…** and **Change path** ask for a path with `askText`.
- **Versions** lists date and size, each with **Restore** and **Restore to…**.
- **Remove** asks with `askConfirm`, and warns when it would delete the only
  copy (C2).
- For a puzzle with no name yet, the tab says to save it first.
- The delete-puzzle confirmation adds that its attachments will be deleted too
  (C3).

## Security

These routes read and write files on your computer, so they need more care than
the rest of the app.

**The problem.** [main.py](../../crossword/http_server/main.py) currently lets
any web site call the API (`allow_origins=["*"]`). While the server runs, a
page you visit in your browser could send requests to it. With attachments,
such a page could make the server copy one of your files over another, or
check files in and so remove them from disk.

**The protections:**

1. Attachment routes refuse a request whose `Origin` header names a different
   site from the one serving the app.
2. They also refuse a request addressed to any host name other than the
   configured one or `localhost`.
3. Paths are fully resolved, including links and `..`, and must then be inside
   your home folder.
4. Paths through hidden files or folders (names starting with `.`) are refused,
   which covers SSH keys and shell start-up files.

Point 4 goes further than the requirements, which only ask for the home folder.

The rest of the API stays open to other sites, including puzzle deletion.
Tightening that is worth doing, but is a separate change.

## Testing

All with pytest.

- **Use cases:** a fake `FilePort` and an in-memory database. Cover unchanged,
  changed, absent and oversized files, check in (including a file that changes
  part way), restore with and without overwrite, and `copy_links`.
- **SQLite adapter:** the cascades, the unique name, and
  `add_version_if_changed`.
- **File adapter:** real temporary folders. Cover the home folder, hidden path
  and symbolic link rules.
- **Routes:** status codes, and refusal of a foreign `Origin`.
- **Browser:** attach a file, change it, Save with no puzzle edits, and check
  that a second version appears. Check a file in, reopen the puzzle and check it
  out.

## Build order

Each step leaves the app working.

1. Tables, domain classes and adapter methods.
2. File port, file adapter and use cases.
3. Routes and security checks.
4. Files tab: attach, list, sync, remove.
5. Automatic syncing and Save As.
6. Versions, restore and change path.
7. Regenerate `docs/dev/endpoints.md`, and update `docs/dev/usecases.md` and
   the wiki's database page.

# Puzzle attachments — requirements

## The problem

While building a puzzle you keep reference material: lists of theme
candidates, notes, clue ideas. These are text files on the Desktop. Nothing
ties them to the puzzle they belong to, and they clutter the Desktop when you
are not working on that puzzle.

This feature keeps those files in the database, linked to the puzzle. You
check one out to the Desktop when you want to work on it, and check it in
again when you are done.

## Words used here

- **Attachment** — a named file kept with one puzzle.
- **Path** — where the file goes on disk when it is checked out.
- **Version** — a zipped copy of the file's contents, stored in the database.
- **Check out** — write the latest version to the path.
- **Check in** — store the file's contents, then delete the file from disk.
- **Sync** — for a file that is checked out, store a new version if its
  contents differ from the latest one. Nothing is deleted.

## Goals

1. Keep any number of files with a puzzle, in the database.
2. Have them on disk only while you want them there.
3. Edit a checked-out file with any editor.
4. Not lose edits, without a manual upload.
5. Get any version back as an ordinary file.

## Requirements

### Attaching

- **A1.** You attach a file by typing or pasting its path. `~` means your home
  folder.
- **A2.** Attaching stores the first version immediately.
- **A3.** The attachment's name is the file name. Two attachments on one
  puzzle cannot have the same name.
- **A4.** Text files are the main use, but any file is accepted. Its bytes are
  stored unchanged.
- **A5.** Files larger than 5 MB are refused.
- **A6.** A puzzle must have been saved under a name before you can attach to
  it.

### Syncing

- **S1.** The app syncs all of a puzzle's attachments when you open, save or
  close the puzzle.
- **S2.** Save must sync even when the puzzle itself has not changed. Today
  such a Save does nothing.
- **S3.** **Sync now** syncs on request.
- **S4.** A file counts as changed when its contents differ from the latest
  version. Its modification time alone does not count.
- **S5.** A sync problem never stops you opening, saving or closing a puzzle.
  It is reported as a message.
- **S6.** A file that is absent or unreadable never removes or replaces a
  stored version.

### Versions

- **V1.** Every changed version is kept. Nothing is trimmed automatically.
- **V2.** Each version is stored in `.zip` format, with the date and time it
  was stored.
- **V3.** An unchanged file does not create a new version.
- **V4.** You can list an attachment's versions, newest first.

### Checking in and out

- **K1.** **Check out** writes the latest version to the attachment's path.
  Nothing is written automatically when you open a puzzle.
- **K2.** **Check in** stores the file and then deletes it from disk. It
  deletes only after confirming that the stored copy matches the file.
- **K3.** If a file cannot be stored (for example, it has grown past 5 MB),
  check in deletes nothing.
- **K4.** Closing or saving a puzzle never deletes a file.

### Status

The puzzle editor lists the attachments, each with one of these:

| Status | Meaning |
|---|---|
| Stored | Only in the database; **Check out** is offered |
| Checked out | On disk and matching the latest version; **Check in** is offered |
| Checked out, changed | On disk with edits not yet stored; **Check in** is offered |
| Cannot read file | Something is at the path but cannot be read |

A file that is not on disk is normal and causes no message. Showing the list
only checks the files. It does not sync them.

### Getting older versions back

- **R1.** You can restore any version to the attachment's path, or to another
  path you give.
- **R2.** A restored file is identical to what was stored.
- **R3.** If checking out or restoring would overwrite a file with different
  contents, the app asks first. If those contents are not stored yet, it says
  so.
- **R4.** Restoring an old version to the attachment's own path makes the file
  differ from the latest version, so the next sync stores it as a new one.

### Changing and removing

- **C1.** You can change an attachment's path, for a file you moved or renamed
  or to have it checked out somewhere else. Its versions are kept.
- **C2.** Removing an attachment deletes all its stored versions, after a
  confirmation. A file on disk is not touched. If there is none, the
  confirmation says the only copy is being deleted.
- **C3.** Deleting a puzzle deletes its attachments and versions, including
  files that are checked in. The confirmation says so. Files on disk are not
  touched.
- **C4.** Renaming a puzzle keeps its attachments.
- **C5.** Save As to a new name gives the new puzzle the same links, starting
  from the latest version of each. Older versions stay with the original.
- **C6.** Save As over an existing puzzle leaves that puzzle's attachments as
  they are.

## How it is stored

Two new tables. Neither changes an existing table, so no migration tool is
needed.

**`puzzle_attachments`** — one row per attachment.

| Column | Contents |
|---|---|
| `id` | Primary key |
| `puzzle_id` | The puzzle; rows are deleted with it |
| `name` | File name, unique within the puzzle |
| `path` | Full path of the file on disk |

**`puzzle_attachment_versions`** — one row per version.

| Column | Contents |
|---|---|
| `id` | Primary key |
| `attachment_id` | The attachment; rows are deleted with it |
| `content` | A `.zip` holding the one file |
| `sha256` | Fingerprint of the unzipped contents, used to detect changes |
| `stored_at` | Date and time |

`puzzle_id` must be the id of the saved puzzle, never of the temporary
working copy the editor edits.

## Fitting the existing design

- New domain classes, one per file: `Attachment` and `AttachmentVersion`.
- A new use-case class, `AttachmentUseCases`.
- Reading and writing files on disk goes through a new port, so tests do not
  need real files. Database access goes through the persistence port.
- New routes under `/api/puzzles/{name}/attachments`.

## Safety and limits

- Paths must be inside your home folder, since the server reads and writes
  them on request.
- This works only when the server and the files are on the same machine.
- **The database is only as current as the last sync.** If you edit a file and
  then delete or move it yourself, edits since the last sync are lost. **Check
  in** avoids this.
- **The database can hold the only copy** of a checked-in file, so it needs to
  be backed up.
- After Save As, both puzzles use the same path. Checking the file in from one
  stores the latest contents in that puzzle only.

## Not included for now

- A command-line sync to run by hand or on a timer.
- A watcher that stores changes the moment you save a file.
- Editing or viewing attachment contents inside the app.
- Comparing two versions.
- Including attachments in puzzle exports.

## Open question

Typing a path is the simplest way to attach, but not the most comfortable.
Should a later step list the files in a chosen folder (the Desktop by
default) so you can pick one?

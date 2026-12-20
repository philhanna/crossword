# AttachmentUseCases

[All use cases](../usecases.md)

- **Source:** [attachment_use_cases.py](../../../crossword/usecases/attachment_use_cases.py)
- **Injected ports:** `PersistencePort`, `FilePort`

Every method below takes `user_id` as its first argument (persistence and
ownership are scoped per user) unless noted otherwise.

Files linked to a puzzle, with every changed version kept — see
[puzzle_attachments_design.md](../../dev/puzzle_attachments_design.md).

Every method needs a saved puzzle (not a working copy), except `copy_links`,
which does not check.

| Method | Returns | Description |
|---|---|---|
| [`attach(puzzle, path)`](attach.md) | `dict` | Link a file and store its first version. |
| [`list_attachments(puzzle)`](list_attachments.md) | `list[dict]` | Each attachment with its status (`stored`, `checked_out`, `changed` or `unreadable`). Stores nothing. |
| [`sync(puzzle)`](sync.md) | `list[dict]` | Store a new version of each changed file and report on each one. |
| [`check_in(puzzle, attachment_id)`](check_in.md) | `dict` | Store a file, then delete it from disk. |
| [`relink(puzzle, attachment_id, path)`](relink.md) | `dict` | Point an attachment at another path, keeping its versions. |
| [`remove(puzzle, attachment_id)`](remove.md) | `None` | Delete an attachment and its versions; the file is left alone. |
| [`list_versions(puzzle, attachment_id)`](list_versions.md) | `list[dict]` | An attachment's versions, newest first. |
| [`restore(puzzle, attachment_id, version_id=None, path=None, overwrite=False)`](restore.md) | `dict` | Write a version to disk (the latest is "check out"). If that would replace different contents and `overwrite` is false, writes nothing and returns `needs_confirm`. |
| [`copy_links(source, target)`](copy_links.md) | `None` | Give a new puzzle the same links (Save As). |

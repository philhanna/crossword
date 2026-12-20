---
name: sync-docs
description: Bring this project's documentation back in step with the code. Use when the user asks to update, refresh, sync, or check the docs, after a refactor or rename that moved modules around, when a tool, endpoint or use case method is added, changed or deleted, or before cutting a release. Covers README.md and docs/**, including the generated endpoint reference and the code links inside the design docs, and the GitHub wiki when the user asks for it.
---

# Sync the docs to the code

Work through steps 1 to 4 in order and report at the end; step 5 is only for
when the user asks for the wiki. Do not commit unless the user asks.

## Scope

In scope: `README.md` and every file under `docs/`.

Out of scope unless the user says otherwise:

- `CHANGELOG.md` and the version in `pyproject.toml` — those belong to the
  bump-version procedure, not to a doc sync.
- The GitHub wiki, a separate checkout at `../crossword.wiki`. README links
  into it for Installation, Configuration and Running the Server. If a change
  invalidates a wiki page, say so in the report rather than editing it. When
  the user does ask for the wiki, follow step 5.

## The three kinds of doc

Treat each file according to its kind. Getting this wrong is the main way
this task goes bad.

| Kind | Files | Rule |
|---|---|---|
| Generated | `docs/dev/endpoints.md`, `docs/dev/endpoints-wiki.md` | Never hand-edit. Run its generator, which writes both. |
| Living reference | `README.md`, `docs/usecases/**`, `docs/dev/frontend.md` | Must describe the code as it is today. Edit freely. |
| Design doc | Every other file under `docs/`: designs, requirements and project plans | A point-in-time record of a proposal. **Do not rewrite the prose to match today's code.** Fix only the links. |

A design doc that argues for a design which shipped differently, or never
shipped at all, is still correct as a record of what was proposed. If one has
gone badly out of date, report it and let the user decide whether to add a
short status note at the top. Never silently rewrite its argument.

## Step 1 — Regenerate what is generated

```bash
python3 tools/dev/gen_endpoints_doc.py
git diff --stat docs/dev/endpoints.md docs/dev/endpoints-wiki.md
```

An empty diff means the route table has not moved. A non-empty diff is the
list of route changes to keep in mind for the rest of the pass.

`endpoints-wiki.md` is the same table with absolute GitHub links, written for
the wiki's `API-Reference` page. When it changes, the wiki page is stale until
someone copies the new file over it.

## Step 2 — Fix the links

```bash
python3 .claude/skills/sync-docs/check_links.py
```

It reports three kinds of rot across README and every doc: `broken` (the
target file is gone, almost always a rename), `anchor` (a `#L<n>` anchor runs
past the end of the file), and `absolute` (a `/home/...` path that should be
relative).

How to fix each:

- **Broken, renamed module.** Find where the code went, then re-point the
  link. Past renames: `http_server/puzzle_handlers.py` → `puzzle_routes.py`,
  `http_server/word_handlers.py` → `word_routes.py`. Confirm the new home with
  `ls crossword/http_server/` and a grep for the function named in the link
  text, rather than assuming the mapping still holds.
- **Broken, deleted code.** The thing is gone. In a living-reference doc,
  remove the claim. In a design doc, keep the sentence and drop the link,
  since the sentence is still part of the record.
- **Stale anchor.** Re-point to the current lines if the code still exists.
  If you cannot pin it down, link the file with no `#L` anchor. A file link
  that is merely imprecise beats a line link that is wrong.
- **Absolute path.** Rewrite relative to the markdown file.

The checker cannot tell that an in-range anchor now points at *different*
code. When a doc links into a file that this step already showed to be heavily
edited, open the linked lines and confirm they still say what the doc claims.

## Step 3 — Reconcile the living reference docs

Most checks below compare a list in a doc with a list from the code. Every
item in the code needs a row, and every row needs an item in the code.

Lists are not enough. Claims about behaviour go stale too, or were never
right: a rotation angle, a sort order, a config file path. Check each one you
touch, and each one about code that changed, against the code itself, not
against a docstring summary or another doc.

**README architecture table** (`## Architecture`):

```bash
ls crossword/ports crossword/adapters crossword/usecases frontend/static/js
```

**README requirements and setup** (`## Requirements`, `## Setup`): compare
with `pyproject.toml`, and the config file paths with the function that builds
them in `crossword/__init__.py`. Linux and macOS use different paths.

**README tools tables** (`### User`, `### Dev`):

```bash
ls tools/user tools/dev
```

Each script gets one row with a one-line description. Delete rows for scripts
that no longer exist. For a new script, read its docstring for the
description instead of guessing from the filename.

**README running the server** (`## Running the server`):

```bash
ls run_server run_server.bat crossword.service
grep -n "host\|port" crossword/http_server/main.py
```

**docs/usecases/** — `usecases.md` holds the class table, each class has its
method table in `<name>/README.md`, and each method has its own page,
`<name>/<method>.md`. `<name>` is the source file's name without
`_use_cases.py`.

This lists methods that have no page, and pages that have no method:

```bash
python3 - <<'PY'
import ast, pathlib
for src in sorted(pathlib.Path("crossword/usecases").glob("*_use_cases.py")):
    name = src.name.removesuffix("_use_cases.py")
    methods = {f.name
               for c in ast.parse(src.read_text()).body
               if isinstance(c, ast.ClassDef) and c.name.endswith("UseCases")
               for f in c.body
               if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")}
    pages = {p.stem for p in pathlib.Path("docs/usecases", name).glob("*.md")} - {"README"}
    for m in sorted(methods - pages):
        print(f"no page    {name}/{m}")
    for m in sorted(pages - methods):
        print(f"no method  {name}/{m}")
PY
grep -rn "UseCases(" crossword/wiring/__init__.py
```

Every public method belongs in its class's table with its real signature and
return type, the name linking to its page:
``| [`load_puzzle(name)`](load_puzzle.md) | `Puzzle` | ... |``. Take the return
type from what the code returns, since a type hint can be wrong. Private
helpers, the leading underscore ones, stay out. The injected-ports column comes
from each constructor. The doc's own convention is that `user_id` is omitted
from every signature, so keep omitting it. A new use-case class also needs a
row in `usecases.md` and its own folder and `README.md`.

**Use case pages.** Each page is a link back to its class, then exactly this
layout:

```markdown
[PuzzleUseCases](README.md) · `load_puzzle`

### UC-002: <Action-Oriented Name>
- **Goal:** <What the actor is trying to accomplish in one sentence>
- **Preconditions:** <State, permissions, or data that must already be true>
- **Main Flow:**
  1. <Actor initiates action>
  2. <System validates / responds>
  3. <Actor confirms / completes step>
- **Success Outcome:** <Observable end state and any side effects>
- **Alternate Flows:**
  - **A1 — <Error condition at step N>:** <System behavior, user message, and recovery or termination state>
  - **A2 — <Error condition at step M>:** <System behavior, user message, and recovery or termination state>
```

- The actor is whoever really calls the method: "Constructor" for the web app
  (name the HTTP route in step 1), "User" for a command-line tool (give the
  command), "Calling code" for a method only other code uses. Find out with a
  grep of `crossword/` and `tools/`.
- Write flows and alternate flows from the code: the use case, then what it
  calls (domain model, adapters) and its route's error handling
  (`http_server/errors.py` and the route module). Give the HTTP status where
  there is a route. Describe what the code does, even if it looks like a bug,
  and put the suspected bug in the report.
- UC numbers are permanent. A new page takes the highest number plus one; never
  renumber, and never reuse a deleted page's number. Find the highest with
  `grep -rhoE "^### UC-[0-9]+" docs/usecases | sort | tail -1`.
- A renamed method keeps its number: `git mv` the page and update its header
  and table link. A deleted method loses its page and its table row.
- A method can change behaviour without changing its signature. Review the
  pages touched by code changes since the pages were last updated:
  `git log --stat "$(git log -1 --format=%h -- docs/usecases)"..HEAD -- crossword/`

**frontend.md** — the file tree, the state table and the side panels:

```bash
ls frontend/static/js/* frontend/static/css
grep -n "tabList\|const labels\|registerActions" -r frontend/static/js
```

Every module belongs in the tree under `## Where things live`, and every
module that keeps state has a row under `## Who owns which state`.

## Step 4 — Sweep for stale names

Grep the docs for things the code no longer has. Build the list from whatever
step 1 and step 3 turned up, plus anything the user mentioned as removed.

```bash
grep -rn "<removed-name>" README.md docs/
```

Check the README table of contents still matches its headings, and that the
prose in `## Using the application` still describes the views the frontend
actually ships. Look for features that are missing as well as ones that are
wrong: go through the menus in `frontend/index.html`, the action bar and
sidebar tabs in `editor/editor.js`, and the commits since the README last
changed:

```bash
git log --oneline "$(git log -1 --format=%h -- README.md)"..HEAD
```

## Step 5 — The wiki (only when asked)

Work in `../crossword.wiki`. Check `git status` there first, so you don't mix
your edits with someone else's.

| Page | How to update it |
|---|---|
| `API-Reference.md` | `cp docs/dev/endpoints-wiki.md ../crossword.wiki/API-Reference.md` |
| `Frontend-Internals.md` | A copy of `docs/dev/frontend.md`, with its relative links made into GitHub URLs and the note at the top kept |
| `User-Guide.md`, `userguide-*.md`, `Home.md` | Written for people using the app. Every user-visible feature needs a page or a section, linked from `User-Guide.md` |
| `Developer-Guide.md`, `Database-Schema.md`, `Contact-Points.md` | Check the layer table and tools, the `CREATE TABLE` statements in `sqlite_persistence_adapter.py`, and the `apiFetch(` calls respectively |
| `Installation.md`, `Configuration.md`, `Running-the-Server.md` | Check against `pyproject.toml`, `samples/config.yaml`, `settings_adapter.py` and `run_server` |

Leave the reference pages that aren't about the app, such as
`Puzzle-Guidelines.md` and `Publishers.md`.

`check_links.py` does not cover the wiki. Check that every `[[...]]` link,
relative link and image you add points at a page or file that exists. You
can't refresh screenshots from the code, so report the ones likely to be out
of date.

## Report

Close with a short list of what changed, then, separately, anything you left
for the user to decide: a design doc that has drifted from what shipped, a
wiki page that now looks wrong, a doc claim you could not verify from the
code. Say plainly which files you edited, in which checkout, and that nothing
is committed.

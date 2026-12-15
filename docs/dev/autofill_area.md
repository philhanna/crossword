# Autofill a selected area — design doc

## Status

Implemented, as described below. It extends [autofill](autofill.md).

## The problem this solves

Autofill fills every blank in the puzzle or nothing. That is not how most
people build a crossword. They work one corner at a time: fill it, look at
the words, try again until they like it, then move on. Today, if one corner
of a fill is poor, the only choices are to take the whole fill back or to
clear words by hand. And a large grid that cannot be filled within the time
limit gets no help at all, even though most of its corners could be filled
one by one.

This design lets the user drag a rectangle over the grid and fill just that
part.

## What the user sees

1. Click **Autofill**. It now offers two choices: **Whole puzzle** (what the
   button does today) and **Selected area**.
2. Choosing **Selected area** turns on area mode. The message line says:
   *"Drag over the area to fill. Esc to cancel."*
3. Drag from one corner of the area to the other. Two kinds of shading show
   what will happen:
   - a darker shade over the rectangle itself;
   - a lighter shade over blank squares outside the rectangle that will also
     be filled.
4. The Autofill button is replaced by **Fill** and **Cancel**. Click
   **Fill**.
5. After a successful fill the mode stays on, the shading stays, and **Fill**
   becomes **Try again**, which swaps in a different fill for the same area,
   and **Cancel** becomes **Done**.
6. Press Esc or click **Done** to leave. What is in the grid stays there.

Dragging again before or after a fill replaces the rectangle. Any other
action, such as Undo, Save or switching to Grid mode, leaves area mode first
and then does what it normally does.

A mode is needed because a plain click already selects a word and opens the
word editor, and shift-click toggles a circle. Permute
([word-drag.js](../../frontend/static/js/editor/word-drag.js)) handles
dragging on the grid the same way. Only one of the two modes can be on at a
time.

## Which words get filled

A rectangle usually cuts through words, and half a word cannot be chosen. The
rule is:

> Fill every incomplete word that has at least one blank square inside the
> rectangle.

Those words are the **chosen words**. All of their blank squares get letters,
including any outside the rectangle. In this example the rectangle is the
three-by-three top left corner of an empty grid with no black squares near it
except those shown:

```
  + + + o o # . . .        +  inside the rectangle
  + + + o o # . . .        o  outside it, but will be filled
  + + + o o # . . .        .  not affected
  o o o # . . . . .        #  black square
  o o o . . . . . .
  # # # . . . . . .
```

The Across words in the top three rows run two squares past the rectangle,
and the Down words in the left three columns run two squares below it. All
of those squares are filled. The words in rows 4 and 5 and in columns 4 and 5
have no blank inside the rectangle, so they are not chosen, although some of
them receive letters from the chosen words.

The lighter shading in step 3 shows this spillover before anything changes,
so the user can adjust the rectangle if it reaches too far.

## Ground rules

All the rules in [autofill.md](autofill.md#ground-rules) still apply:
complete words and letters already placed are kept, locked words are never
touched, no word repeats or nearly repeats another, clues are left alone, and
the fill happens completely or not at all. Two points need care with an area:

1. **Crossing words outside the area must stay possible.** A word that is not
   chosen may still receive a letter where it crosses a chosen word. After
   each trial word, such a word must still have at least one word in the list
   that fits it. Otherwise filling this corner would make the next one
   impossible. If it ends up with no blanks left, it must be a real word from
   the list and not a duplicate.
2. **Problems far away do not block the fill.** A slot elsewhere in the grid
   that no word fits, or a locked word with blanks elsewhere, is only a
   problem if the fill would put a letter in it.

Rule 1 checks each crossing word on its own. It does not promise that all the
remaining words can be filled *together*. Checking that would mean filling
the whole puzzle, which is what the user chose not to do.

## How it works

The search is the one in
[autofill_use_cases.py](../../crossword/use_cases/autofill_use_cases.py),
with one new idea: it knows which words it has to fill.

- It chooses only from the chosen words, still taking the one with the
  fewest candidates first.
- It stops with success as soon as every chosen word is full.
- The dead-end check after each trial word is unchanged, and already covers
  every word that gains a letter, chosen or not.

When no area is given, every incomplete word is chosen, so whole-puzzle
autofill behaves exactly as it does now.

The checks made before searching change as follows:

| Situation | What happens |
|---|---|
| No blank squares in the rectangle | Stop: "There is nothing to fill in that area." |
| No blank squares anywhere, with no area given | Stop: "There is nothing to fill." |
| A chosen word, or a word crossing one of its blanks, has no possible words | Stop: "No words fit 7-Across as it stands." |
| One of the blanks to be filled belongs to a locked word | Stop: "7-Across is locked but not filled in..." |
| The same problems in words the fill does not reach | Ignored |

If the search itself fails, the message names the area, for example: *"No fill
found for the selected area in 10 seconds. The hardest spot was 3-Down..."*
The hardest spot may be a crossing word outside the rectangle, which tells the
user that the area's edge is what is causing the trouble.

## Try again

A fill leaves no blanks in the area, so filling again has to remove the last
fill first. The frontend does this with the calls that already exist:

1. Undo.
2. Autofill the same rectangle, with a new random order.
3. If step 2 fails, Redo, which brings the previous fill back, and show the
   failure message.

So **Try again** can never leave the user with less than they had. It is only
offered while area mode is still on after a fill, when the last undo step is
certain to be that fill.

For this to be safe, `Puzzle.apply_fill` empties the redo list when it changes
something. Otherwise a Redo after **Try again** could write the discarded fill
over the new one.

## Where the code goes

| Layer | Change |
|---|---|
| Domain | [puzzle.py](../../crossword/domain/puzzle.py): `apply_fill` empties the redo list. |
| Use case | `AutofillUseCases.autofill` takes an optional `area`, works out the chosen words, and limits the search to them. |
| Use case | `PuzzleUseCases.autofill` passes `area` through. |
| Domain | [area.py](../../crossword/domain/area.py): the `Area` rectangle. |
| HTTP | `POST /api/puzzles/{name}/autofill` accepts an optional body, described below, defined in [schemas.py](../../crossword/http_server/schemas.py). |
| Frontend | New module `editor/area-fill.js` for the mode, dragging and shading; toolbar changes in [editor.js](../../frontend/static/js/editor/editor.js). |
| Docs | Update `usecases.md`, `frontend.md` and `autofill.md`; regenerate the endpoint list. |

No new port or adapter is needed.

The request body, with rows and columns counted from 1 and both corners
included:

```json
{"area": {"top": 1, "left": 1, "bottom": 5, "right": 5}}
```

No body means the whole puzzle, so existing callers are unaffected. A
rectangle that falls outside the grid, or has `top` greater than `bottom` or
`left` greater than `right`, is rejected with the usual `{"error": "..."}` answer.

### The shading

The frontend works out the lighter shading itself, from the word list it
already has for the puzzle, so it can update while the user drags: take every
incomplete word with a blank inside the rectangle and shade its other blank
squares. This repeats the rule that the server applies. The server's answer is
the one that counts, and a browser test checks that the two agree.

## Tests

Use case, with pytest and a tiny made-up word list:

- Only chosen words are filled; squares belonging to no chosen word stay
  blank.
- A chosen word that runs past the rectangle is filled to its end.
- A fill is rejected if it would leave a crossing word with no possible
  words.
- A crossing word that becomes full is a real word and not a duplicate.
- An impossible slot far from the area does not stop the fill; one that
  crosses it does.
- Locked words: one with blanks far from the area is ignored; one that would
  receive a letter stops the fill.
- An area with no blanks is reported.
- No area gives the same result as before for the same random seed.
- Undo removes the whole fill; after undo and a new fill, the redo list is
  empty.

Endpoint: with and without a body, and a bad rectangle.

The existing whole-puzzle browser test in
[test_autofill.py](../../crossword/tests/frontend/test_autofill.py) needs to
choose **Whole puzzle** from the menu after clicking **Autofill**.

Frontend (Playwright): drag an area and check both shadings; Fill, and check
that exactly the shaded squares got letters; Try again; Esc leaves the letters
in place; Undo removes them.

## Not in the first version

- Areas that are not rectangles, such as adding or removing single squares.
- A keyboard way to choose the area.
- Remembering the area after leaving the mode.
- Word scores, which would make **Try again** far more useful
  ([issue #250](https://github.com/philhanna/crossword/issues/250)).

## Decisions

1. **Menu, not a second button.** Area fill is a choice under **Autofill**.
   This keeps the toolbar short, at the cost of a second click for
   whole-puzzle autofill.
2. **Same time limit.** An area fill gets the same 10 seconds as a whole
   puzzle.

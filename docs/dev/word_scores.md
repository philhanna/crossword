# Word scores — design doc

Covers [issue #250](https://github.com/philhanna/crossword/issues/250):
*filter dictionary words according to a score*.

## Status

Implemented. Where the result differs from the plan below:

- **`get_score` returns `None` for any word without a score,** whether it is
  unscored or not in the list, rather than only for words not in the list. The
  port module has a constant, `DEFAULT_SCORE` (50), that callers use where a
  number is needed. Showing nothing for an unscored word in the suggestion list
  needed that distinction.
- **The quality number is shown at the right edge** of each suggestion row, in
  green, and only for words that have a score.
- **Speed.** On the 438,000-word sample list with random scores, autofill
  filled the same 11×11 and 15×15 grids about as often, and as quickly, as it
  does with no scores (10 of 12 and 6 of 12 against 10 of 12 and 5 of 12, mean
  1.8 s and 6.6 s for both).
- **The wiki** (Configuration and Using suggestions) describes the setting and
  the quality number.

## The problem this solves

The word list is just a list. It says which words exist, and nothing about
which ones are any good. The bundled `samples/words.txt` has about 438,000
entries, and many of them are things no constructor wants in a grid, such as
`AAAAUTOCLUB` or `AAABASEBALLTEAM`. Every part of the app treats them the same
as `OCEAN`:

- **Autofill** picks words in random order, so it will happily fill a corner
  with junk. A fill can be legal and still be unusable.
- **Suggestions** in the word editor are ranked only by how many options the
  crossing words keep. A very obscure word can come out on top.
- **Candidate counts** (the numbers behind the fill-order panel and the
  "no words fit" messages) count junk words as real choices, so a slot can
  look easy when it isn't.

Published word lists solve this by giving every word a **score**, a number
saying how good it is to have in a grid. Peter Broda's list is scored
from 1 to 100, and the issue also mentions that a score could come from a
machine-learning model. This design lets the app read such scores and use them
in three ways:

1. **Filter:** set a minimum score, and words below it are never used.
2. **Rank:** suggestions show, and sort by, how good each word is.
3. **Prefer:** autofill tries good words first.

It does not say where scores come from. Any program that can write a
word-and-number file, whether it copies a published list or runs a model, works.

## The word list file

Each line holds a word and, optionally, a score, with anything at all between
them:

```
OCEAN;85
ocelot  72.5
AAAAUTOCLUB,3
Ocarina
```

The loader reads each line in three steps:

1. **Comments are removed.** The first `#` on the line, and everything after it,
   is stripped off before anything else is done. A line that starts with `#`
   is therefore empty and skipped.
2. **The word** is the first run of consecutive letters on the line, upper or
   lower case (`[A-Za-z]+`). It is stored in lower case, as words are today. A
   line with no letters is skipped.
3. **The score** is the first number after the word: digits, optionally
   followed by a decimal point and more digits (`\d+(\.\d+)?`). Anything
   between the word and the number is a delimiter, so a semicolon, a comma, a
   tab, spaces or `" - "` all work. If there is no number after the word, the
   word is **unscored**.

What follows from those rules:

- Today's files, with one bare word per line, load as before, and every word is
  unscored.
- Scores may be whole or decimal. Lists use 0 to 100, but the app only compares
  scores and does not depend on that range.
- Nothing after the score is read, so extra columns are ignored.
- Anything before the word is ignored too. A line such as `12. ocean 85` gives
  the word `ocean` and the score 85.
- Comments work on any line: `# my words` is skipped, and `ocean 85  # good`
  gives `ocean` with score 85. A `#` cannot be used as a delimiter, since it
  ends the line.
- A minus sign is only a delimiter, so `-5` reads as 5. A score below 1 needs
  its leading zero (`0.5`), because in `.5` the point is a delimiter and the
  score reads as 5.
- Digits inside a word end it. `B2B` is the word `b` with the score 2.
- If a word appears twice, the higher score wins.

This changes one thing about the loader: today a line is read only if it starts
with an uppercase letter, so lines in lower case are skipped. Under the new
rule they are loaded. The existing test that expects `lower` to be left out
([test_dictionary_adapter.py](../../crossword/tests/adapters/test_dictionary_adapter.py))
changes to expect it.

## What the user sees

**A new setting, `min_word_score`.** It sits next to `word_file` in the config
file and on the Settings page. The default is 0, which means no filtering.
The minimum may be a decimal. It is a *default*: the word list keeps every
word, and the minimum is applied when words are suggested or autofilled. When
every word that fits a slot is below the default minimum, the suggestions show
them all instead of showing nothing, and the slot's candidate count includes
them. Autofill never uses them; its minimum can be lowered for the session from
the Autofill menu. Crossing constraints still count every word. Like `word_file`, the default is read when the server
starts, so changing it needs a restart.

**Unscored words are never filtered out.** The minimum applies only to words
that have a score. Otherwise someone who set a minimum of 60 and kept an
unscored list would silently end up with an empty dictionary. When a minimum
is set and the file has no scores at all, the server writes a warning to its
log saying the setting has no effect.

**Suggestions show quality as well as fit.** In the word editor's suggestion
list each word currently shows one number and a bar: how well it leaves its
crossing words. With scores, each word also shows its quality score, and the
list is sorted by crossing fit first and quality second. Words with no score
count as 50, the middle of the usual range.

**Autofill prefers good words.** Within the limits of the minimum, autofill
tries higher-scoring words before lower-scoring ones, so a fill is far more
likely to be one you would keep. Autofill still varies from one run to the
next, so **Try again** still gives a different result (see below).

**A hint when it fails.** If autofill fails and a minimum score is set, the
message ends with *"A lower minimum score may help."* A strict minimum is the
most common reason a good grid can't be filled.

## How autofill uses the scores

Today autofill shuffles each slot's candidates completely at random. Shuffling
by score alone would be the opposite problem: always the same best words in the
same order, so **Try again** would keep giving the same fill.

The design is **best first, shuffled within a band.** Scores are grouped into
bands of 10 points (90 to 99, 80 to 89, and so on). Autofill tries the top band
first, in random order, then the next band, and so on. Two 85s are equally
likely to go first, and an 85 always goes before a 55.

This is cheap. The lookup that finds the words matching a pattern
(`_LengthIndex` in
[autofill_use_cases.py](../../crossword/usecases/autofill_use_cases.py)) keeps
each length's words in a fixed order and finds matches by position in that
order. If that order is best score first, the matches already come out best
first, and only the shuffling within each band is left to do. That is no more
work than the shuffle already done.

The search itself, including the rule that no word repeats another and the
restarts when it gets stuck, does not change. A grid that needs a lower-scoring
word still gets one, because the search backs up and tries the next band when
the top ones lead to a dead end. Best-first may make a hard grid take longer
than a fully random order, so the timings in
[autofill.md](autofill.md) should be measured again once this is in.

## Where the code goes

This fits the existing ports-and-adapters layout.

| Layer | Change |
|---|---|
| Port | [word_list_port.py](../../crossword/ports/word_list_port.py): a new abstract method `get_score(word)` returning the word's score as a number, `None` if it has none (see *Status*). Existing methods keep their meaning. |
| Adapter | [flat_file_word_list_adapter.py](../../crossword/adapters/flat_file_word_list_adapter.py): `load_from_file(path, min_score=0)` reads the word and the optional score as described above, drops scored words below `min_score` (if given; the app leaves it at 0 and filters at query time instead), and remembers each word's score as a number. Unscored words are stored with no score; callers count them as `DEFAULT_SCORE` (50) where a number is needed. |
| Use case | `WordUseCases.get_ranked_suggestions` adds each word's quality to its result and uses it to break ties in crossing fit. `AutofillUseCases` orders candidates best band first. |
| Wiring | [wiring/__init__.py](../../crossword/wiring/__init__.py) reads `min_word_score` and passes it to `WordUseCases` and `AutofillUseCases` as their default. |
| Settings | `min_word_score` is added to the settings adapter's key list (and marked as needing a restart), to the Settings page, and to `samples/config.yaml`. |
| HTTP | The ranked-suggestions response gains a `quality` number on each item, so the existing `score` field keeps its meaning and nothing that reads it breaks. |
| Frontend | The suggestion list in [word-editor.js](../../frontend/static/js/editor/word-editor.js) shows the quality number next to the crossing bar. |
| Autofill | `AutofillUseCases` takes `min_word_score` and leaves lower-scored words out of its index; it also uses it for the hint in failure messages. `get_suggestions` and `get_ranked_suggestions` take an optional `min_score` that overrides the default, and both suggestion endpoints accept a `min_score` query parameter. `autofill` takes the same optional `min_score` (indexes are cached per length and minimum), as does `PuzzleUseCases.autofill` and the `min_score` field of the `POST /api/puzzles/{name}/autofill` body. The UI sets it for the session from the Autofill menu's *Minimum score…* item, or from the prompt offered when a fill fails and the message suggests a lower minimum ([autofill-score.js](../../frontend/static/js/editor/autofill-score.js)); `/api/config` supplies the default. |
| Docs | `autofill.md` (remove "word scores" from the not-yet-done list), `usecases.md`, the wiki's Configuration page. |

Adding an abstract method means every class that stands in for the port,
including the test doubles, must define it.

## What can go wrong

- **A minimum that is too high** leaves too few words, and autofill fails or
  suggestion lists run dry. The hint above is meant to catch this, and the
  default of 0 keeps it from happening to anyone who doesn't ask for it.
- **Scores from different lists don't mean the same thing.** A 60 in one list
  may be a 40 in another. The setting is one number for the one list in use,
  and the doc for the setting should say so.
- **Scored lists can contain words you would not want** (some include
  offensive entries with high scores because they are "fun"). The app doesn't
  judge words. Choosing and editing the list is up to the user.
- **The bundled list stays unscored.** It has no scores to give, so on its own
  this change does nothing until the user points `word_file` at a scored list.
  The repository does not include one; whether a published list may be
  redistributed is a question for each list's license.

## Not in the first version

- **Changing the minimum without a restart.** The adapter could apply a new
  minimum on the fly, but then the autofill lookup tables and the saved search
  results would have to be thrown away at the same moment.
- **Per-puzzle or per-search minimums,** such as a slider in the word editor.
- **A tool to make scores.** For example, a script that counts how often each
  word appears in the puzzles in the database, or in a downloaded collection,
  and writes a word-and-score file. This is where a machine-learning scorer, as
  the issue suggests, would plug in. It needs no change to the app itself.
- **Showing scores on the clue-writing screens** or in puzzle statistics, such
  as the average score of a grid's words.
- **Weighting autofill by score** (a smoother preference than bands).

## Tests

With pytest and a small made-up list with scores:

- Adapter: the word is the first run of letters, in either case, and is stored
  in lower case; the score is the first number after it, whole or decimal, after
  any delimiter (`;`, `,`, tab, spaces, `" - "`); extra columns are ignored;
  `B2B` gives `b` with score 2; a line with no letters is skipped; a `#` ends
  the line, so a line that starts with one is skipped, and a word or score after
  one is not read; a line with no number after the word gives an unscored word;
  the higher of two scores for one word wins; words below `min_score` are
  dropped; unscored words are kept even when `min_score` is high; a decimal
  minimum works; `get_score` returns the score, and `None` for a word not in the
  list.
- An existing unscored upper-case file loads exactly as before, and a
  lower-case line, which used to be skipped, is now loaded.
- Suggestions: the result is sorted by crossing fit, then by quality; each item
  carries `quality`.
- Autofill: with a list where one word per slot has a much higher score, the
  fill uses those words; with a seed, the same fill every time; with different
  seeds and equal scores, different fills; a grid that needs a low-scoring word
  still fills; the failure message includes the hint when `min_score` is set.
- Wiring and settings: `min_word_score` is passed through, an invalid value is
  rejected with a clear message, and changing it is reported as needing a
  restart.
- Frontend (Playwright): with a scored word list, the suggestion list shows the
  quality numbers in order.

## Open questions

1. **Sorting suggestions by crossing fit first.** Decided: crossing fit is the
   main sort and quality only breaks ties, so a good word never wins by leaving
   its crossing words fewer options.
2. **Band width of 10 points.** Narrower bands make autofill more predictable,
   wider ones make **Try again** more varied. This is a constant that is easy
   to adjust after trying it.
3. **The score for unscored words.** 50 is a guess at the middle of the usual
   range. It only matters in mixed lists and in how unscored words sort among
   scored ones.

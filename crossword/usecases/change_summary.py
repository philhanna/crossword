# crossword.usecases.change_summary
"""
Describe in plain English how one version of a puzzle differs from another.

Words are matched by the squares they cover, so renumbering is not a change,
and a word that a grid edit split or merged is not the same word.
"""

# Word numbers are listed only while there are this few
MAX_LISTED = 4


def summarize_changes(old, new) -> list[str]:
    """
    Return one sentence per kind of change from old to new: grid, title,
    circles, answers, loose letters, clues, then locks. Empty if none.
    """
    old_words = _words_by_cells(old)
    new_words = _words_by_cells(new)
    old_letters = _letters(old_words)
    new_letters = _letters(new_words)

    summary = _grid_changes(old, new)
    summary += _title_changes(old, new)
    summary += _circle_changes(old, new)
    answers, described = _answer_changes(old_words, new_words, old_letters, new_letters)
    summary += answers
    summary += _letter_changes(old_letters, new_letters, described)
    summary += _clue_changes(old_words, new_words)
    summary += _lock_changes(old_words, new_words)
    return summary


def _words_by_cells(puzzle) -> dict:
    """Map (direction, cells) to (label, word), Across words first."""
    result = {}
    for direction, words in (("A", puzzle.across_words), ("D", puzzle.down_words)):
        for seq, word in sorted(words.items()):
            result[direction, tuple(word.cell_iterator())] = (f"{seq}{direction}", word)
    return result


def _letters(words) -> dict:
    """Map each filled square to its letter."""
    letters = {}
    for (_, cells), (_, word) in words.items():
        for cell, letter in zip(cells, word.get_text()):
            if letter != " ":
                letters[cell] = letter
    return letters


def _grid_changes(old, new) -> list[str]:
    """A resize, or else the number of black squares added and removed."""
    if old.n != new.n:
        return [f"Resized the grid from {old.n}x{old.n} to {new.n}x{new.n}"]
    old_cells = {tuple(cell) for cell in old.black_cells}
    new_cells = {tuple(cell) for cell in new.black_cells}
    added = len(new_cells - old_cells)
    removed = len(old_cells - new_cells)
    counts = []
    if added:
        counts.append(f"{added} added")
    if removed:
        counts.append(f"{removed} removed")
    return [f"Changed the black squares ({', '.join(counts)})"] if counts else []


def _title_changes(old, new) -> list[str]:
    old_title = (old.title or "").strip()
    new_title = (new.title or "").strip()
    if old_title == new_title:
        return []
    if not new_title:
        return ["Removed the title"]
    verb = "Changed" if old_title else "Set"
    return [f'{verb} the title to "{new_title}"']


def _circle_changes(old, new) -> list[str]:
    old_cells = {tuple(cell) for cell in old.circled_cells}
    new_cells = {tuple(cell) for cell in new.circled_cells}
    return [
        f"{verb} {_count(len(cells), 'circle')}"
        for verb, cells in (("Added", new_cells - old_cells), ("Removed", old_cells - new_cells))
        if cells
    ]


def _answer_changes(old_words, new_words, old_letters, new_letters):
    """
    Sentences about answers that are, or were, complete.

    Returns:
        The sentences, and the set of squares they account for
    """
    filled, changed, erased = [], [], []
    described = set()
    for key in _keys(old_words, new_words):
        cells = key[1]
        old_text = _answer(old_words, key)
        new_text = _answer(new_words, key)
        if old_text == new_text:
            continue
        # A grid edit can make or break a word without any letter changing
        if all(old_letters.get(c) == new_letters.get(c) for c in cells):
            continue
        if old_text and new_text:
            changed.append(new_words[key][0])
        elif new_text:
            filled.append(new_words[key][0])
        else:
            erased.append(old_words[key][0])
        described.update(cells)

    sentences = [
        _sentence(verb, labels, "answer")
        for verb, labels in (("Filled", filled), ("Changed", changed), ("Erased", erased))
        if labels
    ]
    return sentences, described


def _letter_changes(old_letters, new_letters, described) -> list[str]:
    """Sentences about letters that no sentence about answers covers."""
    added = changed = removed = 0
    for cell in (old_letters.keys() | new_letters.keys()) - described:
        before = old_letters.get(cell)
        after = new_letters.get(cell)
        if before is None:
            added += 1
        elif after is None:
            removed += 1
        elif before != after:
            changed += 1
    return [
        f"{verb} {_count(n, 'letter')}"
        for verb, n in (("Added", added), ("Changed", changed), ("Removed", removed))
        if n
    ]


def _clue_changes(old_words, new_words) -> list[str]:
    added, reworded, removed = [], [], []
    for key in _keys(old_words, new_words):
        before = _clue(old_words, key)
        after = _clue(new_words, key)
        if before == after:
            continue
        if not before:
            added.append(new_words[key][0])
        elif not after:
            removed.append(old_words[key][0])
        else:
            reworded.append(new_words[key][0])
    return [
        _sentence(verb, labels, "clue")
        for verb, labels in (("Added", added), ("Reworded", reworded), ("Removed", removed))
        if labels
    ]


def _lock_changes(old_words, new_words) -> list[str]:
    locked, unlocked = [], []
    for key in _keys(old_words, new_words):
        before = key in old_words and old_words[key][1].is_locked()
        after = key in new_words and new_words[key][1].is_locked()
        if after and not before:
            locked.append(new_words[key][0])
        elif before and not after:
            unlocked.append(old_words[key][0])
    return [
        _sentence(verb, labels, "answer")
        for verb, labels in (("Locked", locked), ("Unlocked", unlocked))
        if labels
    ]


def _keys(old_words, new_words) -> list:
    """The keys of both, in the new puzzle's order, then those only in the old."""
    return list(new_words) + [key for key in old_words if key not in new_words]


def _answer(words, key) -> str:
    """The word's answer, or '' if it is missing or incomplete."""
    if key not in words:
        return ""
    text = words[key][1].get_text()
    return "" if " " in text else text


def _clue(words, key) -> str:
    return (words[key][1].get_clue() or "").strip() if key in words else ""


def _sentence(verb, labels, noun) -> str:
    """'Filled 2 answers (1A, 5D)', without the numbers if there are many."""
    text = f"{verb} {_count(len(labels), noun)}"
    if len(labels) <= MAX_LISTED:
        text += f" ({', '.join(labels)})"
    return text


def _count(n, noun) -> str:
    return f"{n} {noun}{'' if n == 1 else 's'}"

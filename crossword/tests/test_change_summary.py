"""
Unit tests for summarize_changes
"""

import pytest

from crossword import Grid, Puzzle
from crossword.usecases.change_summary import summarize_changes


@pytest.fixture
def old():
    return Puzzle(Grid(5))


@pytest.fixture
def new():
    return Puzzle(Grid(5))


def test_no_changes(old, new):
    assert summarize_changes(old, new) == []


def test_filled_answer_counts_its_crossing_letters_once(old, new):
    new.set_text(1, "A", "ABCDE")
    assert summarize_changes(old, new) == ["Filled 1 answer (1A)"]


def test_changed_and_erased_answers(old, new):
    old.set_text(1, "A", "ABCDE")
    new.set_text(1, "A", "VWXYZ")
    assert summarize_changes(old, new) == ["Changed 1 answer (1A)"]
    assert summarize_changes(old, Puzzle(Grid(5))) == ["Erased 1 answer (1A)"]


def test_letters_that_complete_no_answer(old, new):
    new.set_text(1, "A", "AB")
    assert summarize_changes(old, new) == ["Added 2 letters"]
    assert summarize_changes(new, old) == ["Removed 2 letters"]


def test_many_answers_are_only_counted(old, new):
    for seq, word in new.across_words.items():
        word.set_text("ABCDE")
    assert "Filled 10 answers" in summarize_changes(old, new)


def test_clues_and_locks(old, new):
    old.set_clue(1, "D", "Gone")
    new.set_clue(1, "A", "Fresh")
    new.set_locked(1, "A", True)
    assert summarize_changes(old, new) == [
        "Added 1 clue (1A)",
        "Removed 1 clue (1D)",
        "Locked 1 answer (1A)",
    ]


def test_grid_edit_does_not_report_the_words_it_splits(old, new):
    for puzzle in (old, new):
        for word in puzzle.across_words.values():
            word.set_text("ABCDE")
    new.toggle_black_cell(1, 3)
    summary = summarize_changes(old, new)
    assert summary[0] == "Changed the black squares (2 added)"
    assert not [s for s in summary if "Filled" in s or "Changed 1 answer" in s]


def test_resize(old):
    assert summarize_changes(old, Puzzle(Grid(7))) == ["Resized the grid from 5x5 to 7x7"]

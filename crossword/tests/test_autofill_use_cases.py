"""
Unit tests for AutofillUseCases and the puzzle-level pieces it relies on
"""

import pytest
from unittest.mock import Mock

from crossword import Grid, Puzzle
from crossword.adapters.flat_file_word_list_adapter import FlatFileWordListAdapter
from crossword.domain.area import Area
from crossword.usecases import autofill_use_cases
from crossword.usecases.autofill_use_cases import AutofillError, AutofillUseCases
from crossword.usecases.puzzle_use_cases import PuzzleUseCases

THREE_LETTER_WORDS = """
    ace ale ant ape arc are ark art ash ate bad bag bar bat bed bee bet bit
    box bus buy cab can cap car cat cop cow cry cup cut dad day den dig dog
    dot dry due ear eat egg end eve eye fan far fat fed few fin fit fix fly
    fog for fun gap gas get god gum gun guy had ham has hat hen her hid him
    his hit hot how hub hug ice ill ink inn ion its jam jar jaw joy key kid
    kit lab lap law lay leg let lid lip log lot low mad man map mat may men
    met mix mud nap net new nod not now nut oak oar oat odd off oil old one
    our out owe owl pad pan pat paw pay pen pet pie pig pin pit pot put rad
    rag ram ran rat raw ray red rib rid rim rip rod row rub rug run sad sat
    saw say sea see set sew she shy sin sip sir sit six sky sly son sow soy
    spy sub sum sun tab tag tan tap tar tea ten the tie tin tip toe ton too
    top toy try tub two urn use van vat vet war was wax way web wed wet who
    why win wit won yes yet you zip zoo
""".split()


def make_word_list(words, scores=None):
    """A word list of these words; scores maps a word to its score, and words
    not in it are unscored"""
    word_list = FlatFileWordListAdapter()
    word_list._build_index({w.lower() for w in words},
                           {w.lower(): s for w, s in (scores or {}).items()})
    return word_list


def make_puzzle(rows=None, size=3, black=()):
    """An open size x size grid, optionally with letters from rows
    (strings, " " for blank) typed in"""
    grid = Grid(size)
    for r, c in black:
        grid.add_black_cell(r, c, undo=False)
    puzzle = Puzzle(grid)
    for r, row in enumerate(rows or [], start=1):
        for c, letter in enumerate(row, start=1):
            puzzle.set_cell(r, c, letter)
    return puzzle


def all_words(puzzle):
    return list(puzzle.across_words.values()) + list(puzzle.down_words.values())


@pytest.fixture
def autofill_uc():
    return AutofillUseCases(make_word_list(THREE_LETTER_WORDS))


class TestAutofill:

    def test_fills_every_word_with_a_list_word(self, autofill_uc):
        puzzle = make_puzzle()

        result = autofill_uc.autofill(puzzle, seed=1)

        assert result.success
        texts = [w.get_text() for w in all_words(puzzle)]
        assert len(texts) == 6
        assert all(t.lower() in THREE_LETTER_WORDS for t in texts)

    def test_no_repeated_words(self, autofill_uc):
        puzzle = make_puzzle()

        autofill_uc.autofill(puzzle, seed=2)

        texts = [w.get_text() for w in all_words(puzzle)]
        assert len(set(texts)) == len(texts)

    def test_keeps_letters_already_placed(self, autofill_uc):
        puzzle = make_puzzle(["C  ", "   ", "   "])

        result = autofill_uc.autofill(puzzle, seed=3)

        assert result.success
        assert puzzle.get_cell(1, 1) == "C"
        assert puzzle.get_text(1, "A").startswith("C")
        assert puzzle.get_text(1, "D").startswith("C")

    def test_leaves_complete_and_locked_words_alone(self, autofill_uc):
        puzzle = make_puzzle(["RAT", "   ", "   "])
        puzzle.set_locked(1, "A", True)

        result = autofill_uc.autofill(puzzle, seed=4)

        assert result.success
        assert puzzle.get_text(1, "A") == "RAT"
        assert puzzle.get_word(1, "A").is_locked()

    def test_complete_word_missing_from_list_is_kept(self, autofill_uc):
        puzzle = make_puzzle(["QZX", "   ", "   "])

        result = autofill_uc.autofill(puzzle, seed=5)

        # The crossing words must start with Q, Z and X, which no word does
        assert not result.success
        assert puzzle.get_text(1, "A") == "QZX"

    def test_already_full_puzzle_is_reported_and_left_alone(self, autofill_uc):
        puzzle = make_puzzle(["RAT", "   ", "   "])
        autofill_uc.autofill(puzzle, seed=6)
        before = str(puzzle)
        undo_depth = len(puzzle.undo_stack)

        result = autofill_uc.autofill(puzzle, seed=7)

        assert result.message == "There is nothing to fill."
        assert str(puzzle) == before
        assert len(puzzle.undo_stack) == undo_depth

    def test_same_seed_gives_same_fill(self, autofill_uc):
        first, second = make_puzzle(), make_puzzle()

        autofill_uc.autofill(first, seed=42)
        autofill_uc.autofill(second, seed=42)

        assert str(first) == str(second)

    def test_one_undo_removes_whole_fill_and_one_redo_restores_it(self, autofill_uc):
        puzzle = make_puzzle(["C  ", "   ", "   "])
        before = str(puzzle)
        autofill_uc.autofill(puzzle, seed=8)
        filled = str(puzzle)
        assert filled != before

        puzzle.undo()
        assert str(puzzle) == before

        puzzle.redo()
        assert str(puzzle) == filled

    def test_undo_stack_survives_json_round_trip(self, autofill_uc):
        puzzle = make_puzzle(["C  ", "   ", "   "])
        before = str(puzzle)
        autofill_uc.autofill(puzzle, seed=9)

        restored = Puzzle.from_json(puzzle.to_json())
        restored.undo()

        assert str(restored) == before


class TestAutofillFailure:

    def test_impossible_grid_fails_and_changes_nothing(self):
        # Every across word would start with a vowel-less pair that no
        # down word can continue
        uc = AutofillUseCases(make_word_list(["cat", "dog", "pig"]))
        puzzle = make_puzzle()
        before = str(puzzle)

        result = uc.autofill(puzzle, seed=1)

        assert not result.success
        assert "No fill is possible" in result.message
        assert str(puzzle) == before
        assert puzzle.undo_stack == []

    def test_slot_with_no_candidates_is_named(self, autofill_uc):
        puzzle = make_puzzle(["QQ ", "   ", "   "])

        result = autofill_uc.autofill(puzzle, seed=1)

        assert not result.success
        assert "No words fit 1-Across" in result.message
        assert "QQ." in result.message

    def test_empty_word_list_fails_cleanly(self):
        uc = AutofillUseCases(make_word_list([]))
        puzzle = make_puzzle()

        result = uc.autofill(puzzle, seed=1)

        assert not result.success
        assert puzzle.undo_stack == []

    def test_locked_incomplete_word_is_reported(self, autofill_uc):
        puzzle = make_puzzle(["CA ", "   ", "   "])
        puzzle.set_locked(1, "A", True)

        result = autofill_uc.autofill(puzzle, seed=1)

        assert not result.success
        assert "1-Across is locked but not filled in" in result.message

    def test_gives_up_when_time_runs_out(self, autofill_uc, monkeypatch):
        clock = iter(range(0, 1000))
        monkeypatch.setattr(autofill_use_cases.time, "monotonic", lambda: next(clock))
        monkeypatch.setattr(autofill_use_cases, "FIRST_ATTEMPT_BUDGET", 0)
        puzzle = make_puzzle()
        before = str(puzzle)

        result = autofill_uc.autofill(puzzle, time_limit=0, seed=1)

        assert not result.success
        assert "No fill found in 0 seconds" in result.message
        assert str(puzzle) == before


# Two separate 3x3 blocks of white squares, side by side in a 7x7 grid
TWO_BLOCKS = [(r, 4) for r in range(1, 8)] + [(4, c) for c in (1, 2, 3, 5, 6, 7)]
TOP_LEFT = Area(1, 1, 3, 3)


def make_blocks(rows=None):
    return make_puzzle(rows, size=7, black=TWO_BLOCKS)


class TestAutofillArea:

    def test_fills_only_the_words_in_the_area(self, autofill_uc):
        puzzle = make_blocks()

        result = autofill_uc.autofill(puzzle, seed=1, area=TOP_LEFT)

        assert result.success
        assert all(w.is_complete() == TOP_LEFT.contains(*next(iter(w.cell_iterator())))
                   for w in all_words(puzzle))

    def test_word_running_past_the_area_is_filled_to_its_end(self, autofill_uc):
        puzzle = make_puzzle()

        result = autofill_uc.autofill(puzzle, seed=1, area=Area(1, 1, 1, 1))

        assert result.success
        assert puzzle.get_word(1, "A").is_complete()
        assert puzzle.get_word(1, "D").is_complete()
        assert puzzle.get_cell(2, 2) == " "

    def test_crossing_words_keep_a_possible_word(self):
        # CAT fits across the top, but no word starts with A or T
        uc = AutofillUseCases(make_word_list(["cat", "cow"]))
        puzzle = make_puzzle()
        before = str(puzzle)

        result = uc.autofill(puzzle, seed=1, area=Area(1, 2, 1, 2))

        assert not result.success
        assert "No fill is possible for the selected area" in result.message
        assert str(puzzle) == before

    def test_impossible_word_out_of_reach_is_ignored(self, autofill_uc):
        puzzle = make_blocks()
        puzzle.set_cell(1, 5, "Q")
        puzzle.set_cell(1, 6, "Q")

        assert autofill_uc.autofill(puzzle, seed=1, area=TOP_LEFT).success

    def test_impossible_crossing_word_is_reported(self, autofill_uc):
        # No word ends in TT, and row 2 is reached through 1-Down
        puzzle = make_puzzle(["   ", " TT", "   "])

        result = autofill_uc.autofill(puzzle, seed=1, area=Area(1, 1, 1, 1))

        assert not result.success
        assert "No words fit 4-Across" in result.message

    def test_locked_word_out_of_reach_is_ignored(self, autofill_uc):
        puzzle = make_blocks()
        puzzle.set_locked(puzzle.get_numbered_cell(1, 5).seq, "A", True)

        assert autofill_uc.autofill(puzzle, seed=1, area=TOP_LEFT).success

    def test_locked_word_that_would_gain_a_letter_stops_the_fill(self, autofill_uc):
        puzzle = make_puzzle()
        puzzle.set_locked(4, "A", True)

        result = autofill_uc.autofill(puzzle, seed=1, area=Area(1, 1, 1, 1))

        assert not result.success
        assert "4-Across is locked but not filled in" in result.message

    def test_area_with_no_blanks_is_reported(self, autofill_uc):
        puzzle = make_puzzle(["RAT", "   ", "   "])

        # The Down words have blanks below, but none in row 1
        result = autofill_uc.autofill(puzzle, seed=1, area=Area(1, 1, 1, 3))

        assert result.message == "There is nothing to fill in that area."

    @pytest.mark.parametrize("area", [
        Area(0, 1, 2, 2), Area(1, 1, 4, 3), Area(2, 1, 1, 3), Area(1, 3, 3, 2),
    ])
    def test_area_outside_the_grid_is_rejected(self, autofill_uc, area):
        with pytest.raises(AutofillError, match="not inside the grid"):
            autofill_uc.autofill(make_puzzle(), area=area)

    def test_new_fill_after_undo_empties_the_redo_list(self, autofill_uc):
        puzzle = make_puzzle()
        autofill_uc.autofill(puzzle, seed=1, area=TOP_LEFT)
        puzzle.undo()
        assert puzzle.redo_stack

        autofill_uc.autofill(puzzle, seed=2, area=TOP_LEFT)

        assert puzzle.redo_stack == []


# A 3x3 grid whose middle row is black: two separate words, the top and the
# bottom row
TWO_ROWS = [(2, 1), (2, 2), (2, 3)]


def two_rows(top="   ", bottom="   "):
    return make_puzzle([top, "   ", bottom], black=TWO_ROWS)


def row_texts(puzzle):
    """The text of the top row's word and the bottom row's"""
    return [w.get_text() for w in puzzle.across_words.values()]


class TestAutofillScores:

    def test_uses_the_best_scoring_words(self):
        scores = {w: 10 for w in THREE_LETTER_WORDS} | {"ace": 95, "arc": 91}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))

        for seed in range(10):
            puzzle = two_rows()
            assert uc.autofill(puzzle, seed=seed).success
            assert set(row_texts(puzzle)) == {"ACE", "ARC"}

    def test_words_in_a_lower_band_are_used_when_the_top_band_is_not_enough(self):
        scores = {w: 10 for w in THREE_LETTER_WORDS} | {"ace": 95}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))
        puzzle = two_rows()

        assert uc.autofill(puzzle, seed=1).success

        # Only one ACE is allowed, so the other row takes a worse word
        texts = row_texts(puzzle)
        assert "ACE" in texts and len(set(texts)) == 2

    def test_a_word_the_letters_force_is_used_whatever_its_score(self):
        words = [w for w in THREE_LETTER_WORDS if w not in ("bed", "bet")]
        scores = {w: 90 for w in words} | {"bee": 5}
        uc = AutofillUseCases(make_word_list(words, scores))
        puzzle = two_rows(top="BE ", bottom="RAT")

        assert uc.autofill(puzzle, seed=1).success
        assert puzzle.get_text(1, "A") == "BEE"

    def test_equal_scores_are_tried_in_a_random_order(self):
        scores = {w: 80 for w in THREE_LETTER_WORDS}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))
        fills = set()

        for seed in range(30):
            puzzle = two_rows(bottom="RAT")
            uc.autofill(puzzle, seed=seed)
            fills.add(puzzle.get_text(1, "A"))

        assert len(fills) > 5

    def test_scores_within_a_band_are_tried_in_a_random_order(self):
        scores = {w: 80 for w in THREE_LETTER_WORDS} | {"ace": 89.9, "ale": 80.1}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))
        fills = set()

        for seed in range(30):
            puzzle = two_rows(bottom="RAT")
            uc.autofill(puzzle, seed=seed)
            fills.add(puzzle.get_text(1, "A"))

        assert len(fills) > 5

    def test_same_seed_gives_same_fill_with_scores(self):
        scores = {w: i % 7 * 15 for i, w in enumerate(THREE_LETTER_WORDS)}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))
        first, second = make_puzzle(), make_puzzle()

        uc.autofill(first, seed=42)
        uc.autofill(second, seed=42)

        assert str(first) == str(second)

    def test_unscored_words_count_as_the_middle_score(self):
        # CAT has no score, so it sits in the 50s band, above the 40s
        scores = {w: 45 for w in THREE_LETTER_WORDS if w != "cat"}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))

        index = uc._index_for(3)

        assert index.words[0] == "CAT"

    def test_the_index_lists_words_best_score_first(self):
        scores = {w: 10 for w in THREE_LETTER_WORDS} | {"zoo": 99, "zip": 98, "yes": 97}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores))

        assert uc._index_for(3).words[:3] == ["ZOO", "ZIP", "YES"]

    def test_failure_suggests_a_lower_minimum_score_when_one_is_set(self):
        uc = AutofillUseCases(make_word_list(["cat", "dog", "pig"]), min_word_score=60)

        result = uc.autofill(make_puzzle(), seed=1)

        assert result.message.endswith("A lower minimum score may help.")

    def test_a_slot_with_no_words_suggests_a_lower_minimum_score_when_one_is_set(self):
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS), min_word_score=60)

        result = uc.autofill(make_puzzle(["QQ ", "   ", "   "]), seed=1)

        assert "No words fit 1-Across" in result.message
        assert result.message.endswith("A lower minimum score may help.")

    def test_a_call_can_override_the_minimum_score(self):
        scores = {w: 20 for w in THREE_LETTER_WORDS}
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, scores), min_word_score=60)

        assert not uc.autofill(make_puzzle(), seed=1).success
        assert uc.autofill(make_puzzle(), seed=1, min_score=0).success

    def test_a_call_can_raise_the_minimum_score(self):
        uc = AutofillUseCases(make_word_list(["cat", "dog", "pig"], {"cat": 90, "dog": 20, "pig": 20}))

        result = uc.autofill(make_puzzle(), seed=1, min_score=60)

        assert not result.success
        assert result.message.endswith("A lower minimum score may help.")

    def test_an_override_does_not_change_the_default(self):
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS, {"zoo": 5}), min_word_score=60)

        loose = uc._index_for(3, 0)
        default = uc._index_for(3)

        assert "ZOO" in loose.words
        assert "ZOO" not in default.words

    def test_no_hint_without_a_minimum_score(self, autofill_uc):
        result = autofill_uc.autofill(make_puzzle(["QQ ", "   ", "   "]), seed=1)

        assert "minimum score" not in result.message

    def test_no_hint_when_the_failure_is_not_about_words(self):
        uc = AutofillUseCases(make_word_list(THREE_LETTER_WORDS), min_word_score=60)

        result = uc.autofill(make_puzzle(["RAT", "   ", "   "]), seed=1, area=Area(1, 1, 1, 3))

        assert result.message == "There is nothing to fill in that area."


class TestPuzzleUseCasesAutofill:

    def test_saves_the_filled_puzzle(self, autofill_uc):
        persistence = Mock()
        puzzle = make_puzzle()
        persistence.load_puzzle.return_value = puzzle
        puzzle_uc = PuzzleUseCases(persistence, autofill_uc=autofill_uc)

        result = puzzle_uc.autofill(1, "p", seed=1)

        assert result.is_filled()
        persistence.save_puzzle.assert_called_once_with(1, "p", puzzle)

    def test_failure_raises_and_saves_nothing(self):
        persistence = Mock()
        persistence.load_puzzle.return_value = make_puzzle()
        uc = AutofillUseCases(make_word_list(["cat", "dog", "pig"]))
        puzzle_uc = PuzzleUseCases(persistence, autofill_uc=uc)

        with pytest.raises(AutofillError, match="No fill is possible"):
            puzzle_uc.autofill(1, "p", seed=1)

        persistence.save_puzzle.assert_not_called()

    def test_without_a_word_list_raises(self):
        puzzle_uc = PuzzleUseCases(Mock())

        with pytest.raises(AutofillError, match="not available"):
            puzzle_uc.autofill(1, "p")


class TestMinWordScoreFiltersTheIndex:
    def test_scored_words_below_the_minimum_are_left_out(self):
        scores = {"cat": 80, "dog": 20, "pig": 60}
        uc = AutofillUseCases(make_word_list(["cat", "dog", "pig", "cow"], scores), min_word_score=60)

        assert sorted(uc._index_for(3).words) == ["CAT", "COW", "PIG"]

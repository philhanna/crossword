from pathlib import Path
import pytest

from crossword.adapters.flat_file_word_list_adapter import FlatFileWordListAdapter

FIXTURE_WORDS = [
    'hello', 'world', 'python', 'test', 'apple', 'application',
    'cat', 'dog', 'bird', 'bear', 'books', 'book',
]


def make_adapter(words=None):
    adapter = FlatFileWordListAdapter()
    adapter._build_index(set(words or FIXTURE_WORDS))
    return adapter


class TestFlatFileWordListAdapter:
    """Test suite for FlatFileWordListAdapter"""

    @pytest.fixture
    def adapter(self):
        return make_adapter()

    def test_get_all_words(self, adapter):
        words = adapter.get_all_words()
        assert len(words) == 12
        assert 'hello' in words
        assert words == sorted(words)

    def test_get_matches_exact_length(self, adapter):
        matches = adapter.get_matches("^.{4}$")
        assert 'test' in matches
        assert 'book' in matches
        assert 'hello' not in matches

    def test_get_matches_starting_letter(self, adapter):
        matches = adapter.get_matches("^a.*$")
        assert 'apple' in matches
        assert 'application' in matches
        assert 'hello' not in matches

    def test_get_matches_ending_letter(self, adapter):
        matches = adapter.get_matches("^.*e$")
        assert 'apple' in matches
        assert 'hello' not in matches

    def test_get_matches_contains_pattern(self, adapter):
        matches = adapter.get_matches("^.*app.*$")
        assert 'apple' in matches
        assert 'application' in matches
        assert 'hello' not in matches

    def test_get_matches_case_insensitive(self, adapter):
        adapter._words_by_length.setdefault(5, []).append('HELLO')
        matches = adapter.get_matches("^hello$")
        assert any(m.lower() == 'hello' for m in matches)

    def test_get_matches_no_results(self, adapter):
        matches = adapter.get_matches("^xyz$")
        assert matches == []

    def test_get_matches_invalid_pattern(self, adapter):
        with pytest.raises(ValueError):
            adapter.get_matches("[invalid(regex")

    def test_get_matches_with_length(self, adapter):
        matches = adapter.get_matches("^.*$", length=4)
        assert all(len(w) == 4 for w in matches)
        assert 'test' in matches
        assert 'book' in matches
        assert 'hello' not in matches

    def test_get_matches_with_length_no_results(self, adapter):
        assert adapter.get_matches("^.*$", length=99) == []

    def test_get_matches_with_length_and_pattern(self, adapter):
        matches = adapter.get_matches("^b.*$", length=4)
        assert 'bear' in matches   # 4 letters, starts with b
        assert 'book' in matches   # 4 letters, starts with b
        assert 'bird' in matches   # 4 letters, starts with b
        assert 'books' not in matches  # 5 letters, filtered by length

    def test_get_matches_variable_length_regex_respects_length(self):
        """A regex with no built-in length ceiling (e.g. 'c.*t') would also
        match longer words on its own; length=3 must keep those out."""
        adapter = make_adapter(['cat', 'court', 'circuit'])
        matches = adapter.get_matches("^c.*t$", length=3)
        assert matches == ['cat']

    def test_load_from_ascii_file(self, tmp_path):
        word_file = tmp_path / "words.txt"
        word_file.write_text("DELTA\nECHO,5\n\nECHO\nFOXTROT;x\nlower\n", encoding="ascii")

        adapter = FlatFileWordListAdapter()
        adapter.load_from_file(str(word_file))

        assert adapter.get_all_words() == ["delta", "echo", "foxtrot", "lower"]

    @staticmethod
    def load(tmp_path, text, **options):
        word_file = tmp_path / "words.txt"
        word_file.write_text(text, encoding="ascii")
        adapter = FlatFileWordListAdapter()
        adapter.load_from_file(str(word_file), **options)
        return adapter

    @pytest.mark.parametrize("line", [
        "ocean;85", "OCEAN,85", "ocean 85", "Ocean\t85", "ocean - 85",
        "ocean|extra|85", "ocean;85;ignored", "12. ocean 85", "ocean 85  # good",
    ])
    def test_score_is_the_first_number_after_the_word(self, tmp_path, line):
        adapter = self.load(tmp_path, line + "\n")

        assert adapter.get_all_words() == ["ocean"]
        assert adapter.get_score("ocean") == 85

    def test_scores_may_be_decimal(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;72.5\nlake;0.25\nriver 7.\n")

        assert adapter.get_score("ocean") == 72.5
        assert adapter.get_score("lake") == 0.25
        assert adapter.get_score("river") == 7

    def test_word_is_stored_in_lower_case_and_looked_up_in_any_case(self, tmp_path):
        adapter = self.load(tmp_path, "OcEaN;85\n")

        assert adapter.get_all_words() == ["ocean"]
        assert adapter.get_score("OCEAN") == 85

    def test_digits_end_the_word(self, tmp_path):
        adapter = self.load(tmp_path, "B2B\n")

        assert adapter.get_all_words() == ["b"]
        assert adapter.get_score("b") == 2

    def test_minus_sign_is_only_a_delimiter(self, tmp_path):
        assert self.load(tmp_path, "ocean -5\n").get_score("ocean") == 5

    def test_word_without_a_number_is_unscored(self, tmp_path):
        adapter = self.load(tmp_path, "ocean\nlake;x\n")

        assert adapter.get_all_words() == ["lake", "ocean"]
        assert adapter.get_score("ocean") is None
        assert adapter.get_score("lake") is None

    def test_get_score_of_unknown_word_is_none(self, tmp_path):
        assert self.load(tmp_path, "ocean;85\n").get_score("river") is None

    def test_extra_numbers_after_the_score_are_ignored(self, tmp_path):
        assert self.load(tmp_path, "ocean;85;20\n").get_score("ocean") == 85

    @pytest.mark.parametrize("text", ["\n", "123\n", ";;;\n", "# ocean 85\n", "   # lake\n"])
    def test_lines_without_a_word_are_skipped(self, tmp_path, text):
        assert self.load(tmp_path, text).get_all_words() == []

    def test_comment_ends_the_line(self, tmp_path):
        adapter = self.load(tmp_path, "ocean # 85\nlake;40#9\n")

        assert adapter.get_all_words() == ["lake", "ocean"]
        assert adapter.get_score("ocean") is None
        assert adapter.get_score("lake") == 40

    def test_duplicate_word_keeps_the_highest_score(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;30\nOCEAN;80\nocean;50\nocean\n")

        assert adapter.get_all_words() == ["ocean"]
        assert adapter.get_score("ocean") == 80

    def test_min_score_drops_low_scored_words(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;85\nlake;59.9\nriver;60\n", min_score=60)

        assert adapter.get_all_words() == ["ocean", "river"]
        assert adapter.get_score("lake") is None

    def test_min_score_keeps_unscored_words(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;85\nlake;10\nriver\n", min_score=60)

        assert adapter.get_all_words() == ["ocean", "river"]

    def test_min_score_may_be_decimal(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;85.5\nlake;85.4\n", min_score=85.5)

        assert adapter.get_all_words() == ["ocean"]

    def test_min_score_applies_to_a_words_highest_score(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;10\nocean;90\n", min_score=60)

        assert adapter.get_all_words() == ["ocean"]

    def test_min_score_on_a_list_without_scores_warns_and_changes_nothing(self, tmp_path, caplog):
        adapter = self.load(tmp_path, "ocean\nlake\n", min_score=60)

        assert adapter.get_all_words() == ["lake", "ocean"]
        assert "has no effect" in caplog.text

    def test_matches_still_work_on_a_scored_list(self, tmp_path):
        adapter = self.load(tmp_path, "ocean;85\nocelot;72\nlake;40\n")

        assert adapter.get_matches("^oc.*", length=5) == ["ocean"]

    def test_loads_large_project_word_file(self):
        word_file = Path(__file__).resolve().parents[1] / "data" / "words.txt"

        adapter = FlatFileWordListAdapter()
        adapter.load_from_file(str(word_file))

        words = adapter.get_all_words()
        assert len(words) > 70000

    def test_word_pattern_search_project_word_file(self):
        word_file = Path(__file__).resolve().parents[1] / "data" / "words.txt"

        adapter = FlatFileWordListAdapter()
        adapter.load_from_file(str(word_file))

        matches = adapter.get_matches("^a.{4}$")
        assert len(matches) > 0
        assert all(len(w) == 5 for w in matches)
        assert all(w.startswith('a') for w in matches)

        matches = adapter.get_matches("^[aeiou].[aeiou].$")
        assert len(matches) > 0

    def test_load_from_non_ascii_file_raises(self, tmp_path):
        word_file = tmp_path / "words.txt"
        word_file.write_text("cafe\ncaf\u00e9\n", encoding="utf-8")

        adapter = FlatFileWordListAdapter()
        with pytest.raises(Exception, match="Failed to load words from file"):
            adapter.load_from_file(str(word_file))

    def test_load_from_missing_file_raises(self):
        adapter = FlatFileWordListAdapter()
        with pytest.raises(Exception, match="Failed to load words from file"):
            adapter.load_from_file("missing.txt")

"""
FlatFileWordListAdapter - Flat-file word list implementation of the Word List Port

Loads an ASCII dictionary file into memory and provides word matching via regex
patterns. Words are bucketed by length so that callers who know the target
length avoid scanning the full dictionary.
"""

import logging
import re

from crossword.ports.word_list_port import WordListPort

logger = logging.getLogger(__name__)

_WORD = re.compile(r"[A-Za-z]+")
_NUMBER = re.compile(r"\d+(?:\.\d+)?")


class FlatFileWordListAdapter(WordListPort):
    """
    In-memory word dictionary adapter backed by a flat ASCII text file.

    Suitable for moderate dictionary sizes (up to ~100k words).
    """

    def __init__(self):
        """Initialize with empty word list."""
        self._words_by_length: dict[int, list[str]] = {}
        self._scores: dict[str, float] = {}
        self._match_cache: dict[tuple[str, int | None], list[str]] = {}

    def _build_index(self, words: set[str], scores: dict[str, float] | None = None) -> None:
        self._words_by_length = {}
        self._scores = dict(scores or {})
        self._match_cache = {}
        for word in words:
            self._words_by_length.setdefault(len(word), []).append(word)

    def load_from_file(self, file_path: str, min_score: float = 0) -> None:
        """
        Load words from an ASCII text file (one word per line).

        Each line is read in three steps:

        1. The first "#" and everything after it is dropped.
        2. The word is the first run of letters, in either case. A line with
           no letters is skipped.
        3. The score is the first number (digits, optionally with a decimal
           point and more digits) after the word; anything may separate them.
           A word with no number after it is unscored.

        A word that appears more than once keeps its highest score. Scored
        words below min_score are left out; unscored words are always kept.

        Args:
            file_path: Path to text file containing words
            min_score: Lowest score a scored word may have and still be loaded

        Raises:
            Exception: If file reading fails
        """
        try:
            with open(file_path, "r", encoding="ascii") as handle:
                words = set()
                scores = {}
                for line in handle:
                    line = line.split("#", 1)[0]
                    found = _WORD.search(line)
                    if not found:
                        continue
                    word = found.group().lower()
                    words.add(word)
                    number = _NUMBER.search(line, found.end())
                    if number:
                        score = float(number.group())
                        scores[word] = max(score, scores.get(word, score))
        except (OSError, UnicodeDecodeError) as exc:
            raise Exception(f"Failed to load words from file: {exc}")
        if min_score:
            if not scores:
                logger.warning("min_word_score is %s but %s has no scores, so it "
                               "has no effect", min_score, file_path)
            dropped = {word for word, score in scores.items() if score < min_score}
            words -= dropped
            scores = {word: score for word, score in scores.items() if word not in dropped}
        self._build_index(words, scores)

    def get_score(self, word: str) -> float | None:
        """
        Get a word's score.

        Args:
            word: The word to look up (any case)

        Returns:
            The score, or None if the word is unscored or not in the list
        """
        return self._scores.get(word.lower())

    def get_matches(self, pattern: str, length: int = None) -> list[str]:
        """
        Find all words matching a regex pattern.

        Pattern matching is case-insensitive. The regex syntax is Python's
        standard `re` module syntax.

        Args:
            pattern: Python regex pattern (e.g., "^[A-Z]{5}$" for 5-letter words)
            length:  If provided, only words of this exact length are considered.

        Returns:
            List of matching words (lowercase), or empty list if no matches

        Raises:
            ValueError: If pattern is not a valid regex
        """
        cache_key = (pattern, length)
        if cache_key in self._match_cache:
            return self._match_cache[cache_key]

        try:
            regex = re.compile(pattern, re.IGNORECASE)
        except re.error as exc:
            raise ValueError(f"Invalid regex pattern: {exc}")

        if length is not None:
            candidates = self._words_by_length.get(length, [])
        else:
            candidates = (word for bucket in self._words_by_length.values() for word in bucket)
        result = sorted(word for word in candidates if regex.fullmatch(word))
        self._match_cache[cache_key] = result
        return result

    def get_all_words(self) -> list[str]:
        """
        Get all words in the dictionary.

        Returns:
            List of all words in the dictionary (lowercase, sorted)
        """
        return sorted(word for bucket in self._words_by_length.values() for word in bucket)

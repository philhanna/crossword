"""
Word use cases - Word suggestions, validation, and lookup.

Public interface:
  get_suggestions(pattern) -> list[str]
  get_all_words() -> list[str]
  get_word_constraints(word) -> dict
"""

import re
from crossword.domain.letter_list import regexp as letter_regexp
from crossword.domain.word_similarity import find_duplicate, near_duplicate_forms
from crossword.ports.word_list_port import DEFAULT_SCORE, WordListPort

MAX_PATTERN_LENGTH = 200


class WordUseCases:
    """
    Orchestrates word operations via the word list port.

    Constructor injection: takes a WordListPort instance. min_word_score is
    the default lowest score a scored word may have and still be suggested,
    unless that would leave nothing to suggest; a call can override it with its
    own min_score, which is always applied.
    """

    def __init__(self, word_list: WordListPort, min_word_score: float = 0):
        self.word_list = word_list
        self.min_word_score = min_word_score

    def get_suggestions(self, pattern: str, exclude_words: list[str] = None,
                         length: int = None, min_score: float = None) -> list[str]:
        """
        Get word suggestions matching a pattern.

        Pattern is a regex with ? for unknown letters and . for exact position.
        Example: "?HALE" or ".H.LE" (5-letter words with H in position 2, E in position 5).

        Args:
            pattern: Pattern string with wildcards or regex
            exclude_words: Optional list of words already used elsewhere in a
                puzzle; candidates that duplicate or are a near-duplicate
                (e.g. plural) of one of these are left out of the results
            length: Optional exact word length to restrict the search to.
                Since an arbitrary regex puts no ceiling on match length
                (e.g. "C.*T" matches "CAT" and "CROCHET" alike), this is
                what keeps a free-form search scoped to one puzzle slot.
            min_score: Lowest score a scored word may have and still be
                returned. Unscored words are always returned. None uses
                the default given to the constructor, which is ignored if no
                match would pass it.

        Returns:
            List of matching words (lowercase), or empty list if no matches

        Raises:
            ValueError: If pattern is not a valid regex, or longer than
                MAX_PATTERN_LENGTH
        """
        if len(pattern) > MAX_PATTERN_LENGTH:
            raise ValueError(f"pattern too long (max {MAX_PATTERN_LENGTH} characters)")
        # Convert simple pattern (with ?) to regex if needed
        regex_pattern = self._pattern_to_regex(pattern)
        try:
            matches = self.word_list.get_matches(regex_pattern, length=length)
        except ValueError as e:
            raise ValueError(f"Invalid pattern: {e}")
        if exclude_words:
            matches = [m for m in matches if not find_duplicate(m.upper(), exclude_words)]
        return self._filter_by_score(matches, min_score)

    def _filter_by_score(self, words: list[str], min_score: float = None) -> list[str]:
        """
        Leave out scored words below min_score.

        If min_score is None, the default applies, but only while at least one
        word passes it: a slot with nothing but low-scored words still has
        matches, so all of them are returned.
        """
        is_default = min_score is None
        if is_default:
            min_score = self.min_word_score
        if not min_score:
            return words
        kept = []
        for word in words:
            score = self.word_list.get_score(word)
            if score is None or score >= min_score:
                kept.append(word)
        if is_default and not kept:
            return words
        return kept

    def get_all_words(self) -> list[str]:
        """
        Get all words in the dictionary.

        Returns:
            List of all words (lowercase)
        """
        return self.word_list.get_all_words()

    def get_word_constraints(self, word, input_pattern: str = None, cache: dict = None) -> dict:
        """
        Compute letter constraints for a word based on its crossing words.

        For each position in the word, examines the crossing word and determines
        which letters are valid at that position by looking up all dictionary
        words matching the crossing word's current pattern.

        Args:
            word: A Word domain object (AcrossWord or DownWord)
            input_pattern: Optional string of letters and '.' wildcards from
                the live word editor input. Specific letters override the
                word's current text while computing crossing constraints.
                Ignored here (but still applied afterward, by
                get_ranked_suggestions, as a filter on the results) when it
                looks like a real regex rather than one character per
                position — a regex fragment like "[AEIOU]" can't be spliced
                into a single crossing position.

        Returns:
            Dict with keys:
              - word: current text of the word (spaces shown as '.')
              - length: word length
              - crossers: list of per-position constraint dicts, each with:
                  pos, letter, crossing_text, crossing_location,
                  crossing_index, regexp, choices, letter_freq
              - pattern: concatenated regexps (usable as a suggestions pattern)
        """
        word_coords = list(word.cell_iterator())
        word_text = word.get_text()
        crossing_words = word.get_crossing_words()
        effective_chars = list(word_text)
        if input_pattern and not self._is_regex_like(input_pattern):
            for i, ch in enumerate(input_pattern.upper()):
                if i >= len(effective_chars):
                    break
                effective_chars[i] = " " if ch == "." else ch
        effective_word_text = "".join(effective_chars)

        crossers = []
        for i, crossing_word in enumerate(crossing_words):
            crossing_text = crossing_word.get_text()

            # Find where in the crossing word it intersects this word
            crossing_index = 1
            for j, (r, c) in enumerate(crossing_word.cell_iterator()):
                if (r, c) == word_coords[i]:
                    crossing_index = j + 1  # 1-indexed
                    break

            crossing_chars = list(crossing_text)
            if i < len(effective_word_text):
                crossing_chars[crossing_index - 1] = effective_word_text[i]
            # Build regex pattern from crossing word: spaces/blanks become '.'
            crossing_pattern = "^" + re.sub(r"[ ?]", ".", "".join(crossing_chars)) + "$"

            # Look up all words matching the crossing pattern
            cache_key = (crossing_pattern, crossing_word.length)
            if cache is not None and cache_key in cache:
                matches = cache[cache_key]
            else:
                matches = self.word_list.get_matches(crossing_pattern, length=crossing_word.length)
                if cache is not None:
                    cache[cache_key] = matches
            letter_freq = {}
            for m in matches:
                letter = m[crossing_index - 1].upper()
                letter_freq[letter] = letter_freq.get(letter, 0) + 1
            letter_set = set(letter_freq.keys())
            nchoices = len(matches)

            regexp = letter_regexp(letter_set)
            if not regexp:
                # Crossing word not in dictionary — fall back to current letter
                regexp = effective_word_text[i] if effective_word_text[i] != " " else "."
                nchoices = 1

            crossers.append({
                "pos": i + 1,
                "letter": effective_word_text[i],
                "crossing_text": "".join(crossing_chars).replace(" ", "."),
                "crossing_location": crossing_word.location,
                "crossing_index": crossing_index,
                "regexp": regexp,
                "choices": nchoices,
                "letter_freq": letter_freq,
            })

        pattern = "".join(c["regexp"] for c in crossers)

        return {
            "word": effective_word_text.replace(" ", "."),
            "length": word.length,
            "crossers": crossers,
            "pattern": pattern,
        }

    def get_ranked_suggestions(self, word, input_pattern: str = None,
                               min_score: float = None) -> list[dict]:
        """
        Return word candidates for the given word, ranked by crossing viability score.

        For each candidate matching the word's constraint pattern, computes a score
        equal to the sum of crossing-word match counts for each letter in the candidate.
        Higher scores mean the candidate's letters are more common across the crossing
        words, leaving more options open for those words.

        If input_pattern is provided (letters and '.' for wildcards), any position
        with a specific letter overrides the crossing-word constraint at that position.

        If input_pattern instead looks like a real regex (e.g. "C[AEIOU]T"),
        it can't be mapped onto individual crossing positions, so crossing
        constraints are computed from the word's current text as usual, and
        the regex is applied as an additional filter on top of those
        candidates — still ranked by crossing viability score.

        Args:
            word: A Word domain object (AcrossWord or DownWord)
            input_pattern: Optional string of letters and '.' (e.g. "CA..T"),
                or an arbitrary regex (e.g. "C[AEIOU]T")
            min_score: Lowest score a scored word may have and still be
                suggested; unscored words always are. None uses the default
                given to the constructor, which is ignored if no candidate
                would pass it.

        Candidates that duplicate or are a near-duplicate (e.g. plural) of
        another complete word already elsewhere in the puzzle are left out.

        Returns:
            List of dicts, best word first. The crossing viability score (how
            many possibilities the word leaves for its crossing words) is
            compared first, and each word's quality (its score in the word
            list, None if it has none, counted as DEFAULT_SCORE when sorting)
            breaks ties:
              [{"word": "crane", "score": 142, "quality": 85}, ...]

        Raises:
            ValueError: If input_pattern looks like regex but isn't valid,
                or is longer than MAX_PATTERN_LENGTH
        """
        if input_pattern and len(input_pattern) > MAX_PATTERN_LENGTH:
            raise ValueError(f"pattern too long (max {MAX_PATTERN_LENGTH} characters)")

        is_regex = bool(input_pattern) and self._is_regex_like(input_pattern)
        constraints = self.get_word_constraints(word, None if is_regex else input_pattern)
        crossers = constraints["crossers"]
        pattern = constraints["pattern"]

        candidates = self.word_list.get_matches(self._pattern_to_regex(pattern), length=word.length)
        if is_regex:
            try:
                regex = re.compile(self._pattern_to_regex(input_pattern), re.IGNORECASE)
            except re.error as e:
                raise ValueError(f"Invalid pattern: {e}")
            candidates = [c for c in candidates if regex.fullmatch(c)]

        other_words = self.get_other_complete_words(word)
        candidates = [c for c in candidates if not find_duplicate(c.upper(), other_words)]
        candidates = self._filter_by_score(candidates, min_score)

        def score(candidate):
            total = 0
            for i, crosser in enumerate(crossers):
                if i < len(candidate):
                    letter = candidate[i].upper()
                    total += crosser["letter_freq"].get(letter, 0)
            return total

        ranked = [{"word": c, "score": score(c), "quality": self.word_list.get_score(c)}
                  for c in candidates]
        return sorted(
            ranked,
            key=lambda x: (x["score"], DEFAULT_SCORE if x["quality"] is None else x["quality"]),
            reverse=True,
        )

    def get_candidate_count(self, word, cache: dict = None) -> int:
        """
        Return how many dictionary words satisfy the word's current crossing
        constraints.

        Args:
            word: A Word domain object (AcrossWord or DownWord)

        Returns:
            Number of matching candidates, after the same score and duplicate
            filtering that get_ranked_suggestions applies
        """
        constraints = self.get_word_constraints(word, cache=cache)
        pattern = self._pattern_to_regex(constraints["pattern"])

        # Apply the same exclusions as get_ranked_suggestions so the count
        # always equals the number of suggestions shown.
        other_words = tuple(self.get_other_complete_words(word))

        # With a cache, slots that share a pattern and the same other words
        # reuse the finished count, and all slots share one duplicate set.
        count_key = ("count", pattern, word.length, other_words)
        if cache is not None and count_key in cache:
            return cache[count_key]

        forbidden_key = ("forbidden", other_words)
        if cache is not None and forbidden_key in cache:
            forbidden = cache[forbidden_key]
        else:
            forbidden = near_duplicate_forms(other_words)
            if cache is not None:
                cache[forbidden_key] = forbidden

        matches = self.word_list.get_matches(pattern, length=word.length)
        matches = [m for m in matches if m.upper() not in forbidden]
        count = len(self._filter_by_score(matches))
        if cache is not None:
            cache[count_key] = count
        return count

    # Helper methods

    def get_other_complete_words(self, word) -> list[str]:
        """
        Return the text of every other complete word in word's puzzle,
        excluding word itself.

        Args:
            word: A Word domain object (AcrossWord or DownWord)

        Returns:
            List of word texts (uppercase)
        """
        puzzle = word.puzzle
        return [
            w.get_text() for w in list(puzzle.across_words.values()) + list(puzzle.down_words.values())
            if (w.seq, w.direction) != (word.seq, word.direction) and w.is_complete()
        ]

    def _pattern_to_regex(self, pattern: str) -> str:
        """
        Convert a simple pattern with ? wildcards to a regex pattern.

        Example: "?HALE" -> "^.HALE$" (case-insensitive)
        If pattern already looks like regex, return as-is.

        Args:
            pattern: Pattern with ? for unknown or a regex

        Returns:
            Regex pattern string
        """
        # If already contains regex syntax, add anchors if missing
        if self._is_regex_like(pattern):
            p = pattern
            if not p.startswith("^"):
                p = "^" + p
            if not p.endswith("$"):
                p = p + "$"
            return p

        # Convert ? to . (any character) and ^ . $ anchors
        escaped = pattern.replace("?", ".")
        return f"^{escaped}$"

    def _is_regex_like(self, pattern: str) -> bool:
        """
        Heuristic for whether a pattern is a real regex, as opposed to a
        simple letters-and-wildcards pattern that maps one character to one
        word position.
        """
        return any(c in pattern for c in "[]()*+^$|")

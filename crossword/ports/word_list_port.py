"""
Word List Port - Word dictionary lookup

This port defines the contract for word list operations.
Implementations may load the word list into memory, query a database, or fetch from an API.
"""

from abc import ABC, abstractmethod

# What a word without a score counts as where a number is needed, such as
# ranking suggestions: the middle of the usual 0 to 100 range
DEFAULT_SCORE = 50


class WordListPort(ABC):
    """
    Abstract interface for word list operations (dictionary lookup, word suggestions).
    """

    @abstractmethod
    def get_matches(self, pattern: str, length: int = None) -> list[str]:
        """
        Find all words matching a regex pattern.

        Pattern matching is case-insensitive. The regex syntax is Python's
        standard `re` module syntax.

        Args:
            pattern: Python regex pattern (e.g., "^[A-Z]{5}$" for 5-letter words)
            length:  If provided, only words of this exact length are considered.
                     Callers should supply this whenever the target length is known,
                     as it avoids scanning irrelevant words.

        Returns:
            List of matching words (lowercase), or empty list if no matches

        Raises:
            ValueError: If pattern is not a valid regex
        """
        pass

    @abstractmethod
    def get_score(self, word: str) -> float | None:
        """
        Get a word's score, a number saying how good the word is to have in a
        grid (higher is better).

        Args:
            word: The word to look up (any case)

        Returns:
            The score, or None if the word has no score: it is unscored, or
            not in the list. Callers that need a number use DEFAULT_SCORE.
        """
        pass

    @abstractmethod
    def get_all_words(self) -> list[str]:
        """
        Get all words in the dictionary.

        Returns:
            List of all words in the dictionary (uppercase)
        """
        pass

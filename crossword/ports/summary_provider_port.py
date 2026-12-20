"""
Summary Provider Port — encyclopedia summary lookup.
"""

from abc import ABC, abstractmethod
from typing import Optional

from crossword.domain.article_summary import ArticleSummary


class SummaryProviderPort(ABC):

    @abstractmethod
    def lookup(self, word: str) -> Optional[ArticleSummary]:
        """
        Return a summary of the article about *word*.

        Args:
            word: The word to look up (case-insensitive).

        Returns:
            The summary, or None if there is no single article about the word.
        """
        pass

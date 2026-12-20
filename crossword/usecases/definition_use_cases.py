"""
Definition use cases - word definition lookup.

Public interface:
  lookup(word) -> dict
"""

import logging
from dataclasses import asdict
from typing import Optional

from crossword.ports.definition_port import DefinitionNotFound, DefinitionProviderPort
from crossword.ports.summary_provider_port import SummaryProviderPort

logger = logging.getLogger(__name__)


class DefinitionUseCases:
    """
    Orchestrates word definition lookups via the definition provider port.

    Constructor injection: takes a DefinitionProviderPort instance and, if
    encyclopedia summaries are wanted, a SummaryProviderPort instance.
    """

    def __init__(self, definition_port: DefinitionProviderPort,
                 summary_port: Optional[SummaryProviderPort] = None):
        self.definition_port = definition_port
        self.summary_port = summary_port

    def lookup(self, word: str) -> dict:
        """
        Look up definitions, and optionally a summary, for a word.

        A failure in either source does not hide the other's result.

        Args:
            word: The word to look up (case-insensitive).

        Returns:
            Dict with keys:
              - word: the looked-up word (lowercase)
              - entries: list of dicts, each with:
                  - part_of_speech: string (e.g. "noun", "verb")
                  - definitions: list of dicts with keys:
                      - text: definition text
                      - example: optional example sentence (str or None)
              - summary: dict with keys title, text and url, or None
              - definitions_failed: True if the definition provider failed

        Raises:
            DefinitionNotFound: If neither source has anything for the word.
            Exception: Any error from the definition provider, if there is no
                summary to show instead.
        """
        summary = self._lookup_summary(word)
        entries = []
        failed = False
        try:
            entries = self._lookup_entries(word)
        except DefinitionNotFound:
            if summary is None:
                raise
        except Exception:
            if summary is None:
                raise
            logger.warning("Definition lookup failed for %r", word, exc_info=True)
            failed = True
        return {
            "word": word.lower(),
            "entries": entries,
            "summary": summary,
            "definitions_failed": failed,
        }

    def _lookup_summary(self, word: str) -> Optional[dict]:
        """The summary as a dict, or None if disabled, missing or failed."""
        if self.summary_port is None:
            return None
        try:
            summary = self.summary_port.lookup(word)
        except Exception:
            logger.warning("Summary lookup failed for %r", word, exc_info=True)
            return None
        return asdict(summary) if summary else None

    def _lookup_entries(self, word: str) -> list[dict]:
        """The definition provider's entries as dicts."""
        result = self.definition_port.lookup(word)
        return [
            {
                "part_of_speech": entry.part_of_speech.value,
                "definitions": [
                    {"text": d.text, "example": d.example}
                    for d in entry.definitions
                ],
            }
            for entry in result.entries
        ]

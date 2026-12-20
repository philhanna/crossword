from dataclasses import dataclass


@dataclass(frozen=True)
class ArticleSummary:
    """A short encyclopedia summary of a word, with a link to the full article."""
    title: str
    text: str
    url: str

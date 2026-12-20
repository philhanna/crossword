"""
Adapter that fetches article summaries from Wikipedia's REST API.

API reference: https://en.wikipedia.org/api/rest_v1/#/Page%20content/get_page_summary__title_

Only pages of type "standard" are returned, so "may refer to"
(disambiguation) pages are skipped.
"""
from typing import Optional
from urllib.parse import quote

import requests

from crossword.domain.article_summary import ArticleSummary
from crossword.ports.summary_provider_port import SummaryProviderPort

_BASE_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"

# Wikimedia's API etiquette policy requires a descriptive User-Agent header.
_HEADERS = {"User-Agent": "crossword/1.0 (https://github.com/philhanna/crossword)"}

_TIMEOUT_SECONDS = 10


class WikipediaAPISummary(SummaryProviderPort):
    """``SummaryProviderPort`` implementation backed by Wikipedia's REST API."""

    def lookup(self, word: str) -> Optional[ArticleSummary]:
        """Return the summary of the article about *word*, or None.

        The word is tried capitalized, then in upper case. The first page that
        exists decides the result.

        Raises:
            requests.RequestException: The API could not be reached or returned
                an error other than HTTP 404.
        """
        for title in dict.fromkeys([word.capitalize(), word.upper()]):
            url = _BASE_URL.format(title=quote(title, safe=""))
            resp = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT_SECONDS)
            if resp.status_code == 404:
                continue
            resp.raise_for_status()
            return _to_summary(resp.json())
        return None


def _to_summary(data: dict) -> Optional[ArticleSummary]:
    """Convert an API response to an ``ArticleSummary``, or None if it is not an article."""
    if data.get("type") != "standard" or not data.get("extract"):
        return None
    return ArticleSummary(
        title=data["title"],
        text=data["extract"],
        url=data["content_urls"]["desktop"]["page"],
    )

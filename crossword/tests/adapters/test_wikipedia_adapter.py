from unittest.mock import MagicMock, patch

import pytest

from crossword.adapters.wikipedia_api_summary_adapter import WikipediaAPISummary

_GET = "crossword.adapters.wikipedia_api_summary_adapter.requests.get"


def _response(status, page_type="standard"):
    resp = MagicMock(status_code=status)
    resp.json.return_value = {
        "type": page_type,
        "title": "Oreo",
        "extract": "A cookie.",
        "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Oreo"}},
    }
    return resp


def test_lookup_returns_summary():
    with patch(_GET, return_value=_response(200)):
        summary = WikipediaAPISummary().lookup("OREO")

    assert (summary.title, summary.text) == ("Oreo", "A cookie.")


def test_lookup_skips_disambiguation_pages():
    with patch(_GET, return_value=_response(200, "disambiguation")):
        assert WikipediaAPISummary().lookup("ENO") is None


@pytest.mark.parametrize("statuses, found", [([404, 200], True), ([404, 404], False)])
def test_lookup_tries_upper_case_after_404(statuses, found):
    with patch(_GET, side_effect=[_response(s) for s in statuses]) as mock_get:
        summary = WikipediaAPISummary().lookup("NASA")

    assert (summary is not None) == found
    assert mock_get.call_args.args[0].endswith("/NASA")

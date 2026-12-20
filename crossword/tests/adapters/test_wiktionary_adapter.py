from unittest.mock import MagicMock, patch

import pytest
import requests

from crossword.adapters.wiktionary_api_definition_adapter import WiktionaryAPIDefinition
from crossword.ports.definition_port import DefinitionNotFound

_GET = "crossword.adapters.wiktionary_api_definition_adapter.requests.get"

_ENGLISH = {"en": [{"partOfSpeech": "Noun", "definitions": [{"definition": "A <b>thing</b>"}]}]}


def _response(status, body=None):
    resp = MagicMock(status_code=status)
    resp.json.return_value = body or {}
    if status >= 400:
        resp.raise_for_status.side_effect = requests.HTTPError(str(status))
    return resp


def _fake_get(pages):
    def get(url, headers):
        title = url.rsplit("/", 1)[-1]
        return pages.get(title, _response(404))
    return get


def _titles(mock_get):
    return [c.args[0].rsplit("/", 1)[-1] for c in mock_get.call_args_list]


@pytest.mark.parametrize("pages, expected_titles", [
    ({"yoda": _response(200, _ENGLISH)}, ["yoda"]),
    ({"Yoda": _response(200, _ENGLISH)}, ["yoda", "Yoda"]),
    ({"yoda": _response(200, {"fr": []}), "Yoda": _response(200, _ENGLISH)}, ["yoda", "Yoda"]),
    ({"YODA": _response(200, _ENGLISH)}, ["yoda", "Yoda", "YODA"]),
])
def test_lookup_tries_capitalizations_in_order(pages, expected_titles):
    with patch(_GET, side_effect=_fake_get(pages)) as mock_get:
        result = WiktionaryAPIDefinition().lookup("YODA")

    assert _titles(mock_get) == expected_titles
    assert result.word == "yoda"
    assert result.entries[0].definitions[0].text == "A thing"


def test_lookup_raises_not_found_when_no_capitalization_matches():
    with patch(_GET, side_effect=_fake_get({})):
        with pytest.raises(DefinitionNotFound):
            WiktionaryAPIDefinition().lookup("zzzz")


def test_lookup_propagates_other_http_errors():
    with patch(_GET, side_effect=_fake_get({"yoda": _response(429)})):
        with pytest.raises(requests.HTTPError):
            WiktionaryAPIDefinition().lookup("yoda")

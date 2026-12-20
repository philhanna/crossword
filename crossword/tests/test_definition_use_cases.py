from unittest.mock import MagicMock

import pytest

from crossword.domain import ArticleSummary, Definition, LexicalEntry, PartOfSpeech, WordResult
from crossword.ports import DefinitionNotFound
from crossword.usecases.definition_use_cases import DefinitionUseCases

_RESULT = WordResult("oreo", [LexicalEntry(PartOfSpeech.NOUN, [Definition("A cookie")])])
_SUMMARY = ArticleSummary("Oreo", "A cookie.", "https://example.org/Oreo")


def _use_cases(definitions, summary):
    definition_port, summary_port = MagicMock(), MagicMock()
    definition_port.lookup.side_effect = [definitions]
    summary_port.lookup.side_effect = [summary]
    return DefinitionUseCases(definition_port, summary_port)


@pytest.mark.parametrize("definitions, summary, entry_count, has_summary, failed", [
    (_RESULT, _SUMMARY, 1, True, False),
    (_RESULT, None, 1, False, False),
    (_RESULT, OSError(), 1, False, False),
    (DefinitionNotFound("oreo"), _SUMMARY, 0, True, False),
    (OSError(), _SUMMARY, 0, True, True),
])
def test_lookup_combines_sources(definitions, summary, entry_count, has_summary, failed):
    result = _use_cases(definitions, summary).lookup("OREO")

    assert len(result["entries"]) == entry_count
    assert (result["summary"] is not None) == has_summary
    assert result["definitions_failed"] == failed


@pytest.mark.parametrize("error", [DefinitionNotFound("oreo"), OSError()])
def test_lookup_raises_when_there_is_nothing_to_show(error):
    with pytest.raises(type(error)):
        _use_cases(error, None).lookup("OREO")


def test_lookup_without_summary_port():
    definition_port = MagicMock()
    definition_port.lookup.return_value = _RESULT

    assert DefinitionUseCases(definition_port).lookup("OREO")["summary"] is None

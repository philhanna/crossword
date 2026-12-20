"""
Dependency wiring module - assembles adapters and injects them into use cases.

Single entry point: make_app(config) returns an AppContainer with all use cases,
ready for HTTP handlers or CLI commands to call.
"""

import logging
import math

from crossword.adapters.random_grid_generator_adapter import RandomGridGeneratorAdapter
from crossword.adapters.xd_grid_generator_adapter import XdGridGeneratorAdapter
from crossword.adapters.acrosslite_export_adapter import AcrossLiteExportAdapter
from crossword.adapters.acrosslite_import_adapter import AcrossLiteImportAdapter
from crossword.adapters.puz_import_adapter import PuzImportAdapter
from crossword.adapters.xd_import_adapter import XdImportAdapter
from crossword.adapters.ipuz_import_adapter import IpuzImportAdapter
from crossword.adapters.ccxml_import_adapter import CcxmlImportAdapter
from crossword.adapters.ccxml_export_adapter import CcxmlExportAdapter
from crossword.adapters.nytimes_export_adapter import NYTimesExportAdapter
from crossword.adapters.solver_pdf_export_adapter import SolverPdfExportAdapter
from crossword.adapters.solved_pdf_export_adapter import SolvedPdfExportAdapter
from crossword.adapters.puz_export_adapter import PuzExportAdapter
from crossword.adapters.xd_export_adapter import XdExportAdapter
from crossword.adapters.ipuz_export_adapter import IpuzExportAdapter
from crossword.adapters.dictionary_api_definition_adapter import DictionaryAPIDefinition
from crossword.adapters.wiktionary_api_definition_adapter import WiktionaryAPIDefinition
from crossword.adapters.wikipedia_api_summary_adapter import WikipediaAPISummary
from crossword.adapters.flat_file_word_list_adapter import FlatFileWordListAdapter
from crossword.adapters.sqlite_persistence_adapter import SQLitePersistenceAdapter
from crossword.adapters.local_file_adapter import LocalFileAdapter
from crossword.usecases.attachment_use_cases import AttachmentUseCases
from crossword.usecases.autofill_use_cases import AutofillUseCases
from crossword.usecases.puzzle_use_cases import PuzzleUseCases
from crossword.usecases.word_use_cases import WordUseCases
from crossword.usecases.export_use_cases import ExportUseCases
from crossword.usecases.import_use_cases import ImportUseCases
from crossword.usecases.definition_use_cases import DefinitionUseCases
from crossword.usecases.compare_use_cases import CompareUseCases

# Registry of selectable DefinitionProviderPort implementations, keyed by the
# 'definition_provider' config value.
DEFINITION_PROVIDERS = {
    "dictionaryapi": DictionaryAPIDefinition,
    "wiktionary": WiktionaryAPIDefinition,
}


class AppContainer:
    """
    Container holding all use cases and their dependencies.

    Instances are created by make_app() and used by HTTP handlers/CLI.
    Single-threaded; one container per process.
    """

    def __init__(self, puzzle_uc, word_uc, export_uc=None, import_uc=None,
                 definition_uc=None, config=None, compare_uc=None,
                 attachment_uc=None):
        self.puzzle_uc = puzzle_uc
        self.word_uc = word_uc
        self.export_uc = export_uc
        self.import_uc = import_uc
        self.definition_uc = definition_uc
        self.compare_uc = compare_uc
        self.attachment_uc = attachment_uc
        self.config = config or {}


def make_app(config=None):
    """
    Assemble adapters and wire them into use cases.

    Args:
        config: Dict with optional keys 'dbfile' and 'word_file'
                (or None to use the platform default config path).
                If 'word_file' is omitted, the word list starts empty.
                'min_word_score' is the default lowest score a scored word may
                have and still be suggested or autofilled.

    Returns:
        AppContainer instance with all use cases ready to use

    Raises:
        Exception: If adapters fail to initialize (e.g., database not found, word file missing)
    """
    if config is None:
        # Import here to avoid circular imports and module shadowing
        from crossword import init_config
        config = init_config()

    log_level = getattr(logging, config.get("log_level", "INFO").upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s",
        datefmt="%H:%M:%S",
        force=True,
    )

    logger = logging.getLogger(__name__)
    logger.info("Configuration:")
    for key, value in config.items():
        logger.info("%s = %r", key, value)

    # ========================================================================
    # Validate required config keys
    # ========================================================================

    # ========================================================================
    # Instantiate Adapters
    # ========================================================================

    dbfile = config.get("dbfile")
    if not dbfile:
        raise ValueError("config['dbfile'] is required")
    persistence = SQLitePersistenceAdapter(dbfile)

    # Word list adapter — flat file only
    word_file = config.get("word_file")
    min_word_score = _min_word_score(config)
    word_adapter = FlatFileWordListAdapter()
    if word_file:
        word_adapter.load_from_file(word_file)

    # Export adapters
    acrosslite_adapter = AcrossLiteExportAdapter(author_name=config.get("author_name"))
    xml_adapter = CcxmlExportAdapter(author_name=config.get("author_name"))
    nytimes_adapter = NYTimesExportAdapter(
        author_name=config.get("author_name"),
        author_address=config.get("author_address"),
        author_email=config.get("author_email"),
    )
    solver_pdf_adapter = SolverPdfExportAdapter()
    solved_pdf_adapter = SolvedPdfExportAdapter()
    puz_export_adapter = PuzExportAdapter(author_name=config.get("author_name"))
    xd_export_adapter = XdExportAdapter(author_name=config.get("author_name"))
    ipuz_export_adapter = IpuzExportAdapter(author_name=config.get("author_name"))

    # ========================================================================
    # Instantiate Use Cases (with constructor injection)
    # ========================================================================

    acrosslite_import_adapter = AcrossLiteImportAdapter()
    xd_import_adapter = XdImportAdapter()
    puz_import_adapter = PuzImportAdapter()
    ipuz_import_adapter = IpuzImportAdapter()
    ccxml_import_adapter = CcxmlImportAdapter()

    xdfile = config.get("xdfile")
    grid_generator = XdGridGeneratorAdapter(xdfile) if xdfile else RandomGridGeneratorAdapter()

    word_uc = WordUseCases(word_adapter, min_word_score=min_word_score)
    autofill_uc = AutofillUseCases(word_adapter, min_word_score=min_word_score)
    puzzle_uc = PuzzleUseCases(persistence, word_uc=word_uc, grid_generator=grid_generator,
                               autofill_uc=autofill_uc)
    export_uc = ExportUseCases(persistence, acrosslite_adapter, xml_adapter, nytimes_adapter, solver_pdf_adapter, solved_pdf_adapter, puz_export_adapter, xd_export_adapter, ipuz_export_adapter)
    import_uc = ImportUseCases(persistence, acrosslite_import_adapter, xd_import_adapter, puz_import_adapter, ipuz_import_adapter, ccxml_import_adapter)

    compare_uc = CompareUseCases(persistence, import_uc)
    attachment_uc = AttachmentUseCases(persistence, LocalFileAdapter())

    if not config.get("host"):
        raise ValueError("config['host'] is required")
    if not config.get("port"):
        raise ValueError("config['port'] is required")

    definition_provider = config.get("definition_provider", "wiktionary")
    definition_provider_cls = DEFINITION_PROVIDERS.get(definition_provider)
    if definition_provider_cls is None:
        raise ValueError(
            f"Unknown config['definition_provider'] {definition_provider!r}; "
            f"must be one of {sorted(DEFINITION_PROVIDERS)}"
        )
    summary_port = WikipediaAPISummary() if _is_on(config, "wikipedia_summary") else None
    definition_uc = DefinitionUseCases(definition_provider_cls(), summary_port)

    # ========================================================================
    # Assemble Container
    # ========================================================================

    return AppContainer(puzzle_uc, word_uc, export_uc, import_uc,
                        definition_uc=definition_uc, config=config, compare_uc=compare_uc,
                        attachment_uc=attachment_uc)


def _is_on(config, key):
    """True unless the config value is "off"; an unquoted off in YAML loads as False."""
    return config.get(key, "on") not in (False, "off")


def _min_word_score(config):
    """The config's min_word_score as a number; 0 (keep every word) if absent.

    The settings page saves values as text, so a string such as "60" is fine.
    """
    value = config.get("min_word_score")
    if value in (None, ""):
        return 0
    try:
        if isinstance(value, bool):
            raise ValueError
        score = float(value)
        if not math.isfinite(score):
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError(f"config['min_word_score'] must be a number, not {value!r}")
    return score

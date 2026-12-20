"""
Ports (Interfaces/Contracts) for the Hexagonal Architecture

This package defines the abstract interfaces (ports) that adapters must implement.
Ports are technology-agnostic contracts that define what operations are needed
but not how they are implemented.

Adapters implement these ports to provide concrete implementations (e.g., SQLite, file system).
"""

from .persistence_port import (
    PersistencePort, PersistenceError, PuzzleNotFoundError, PuzzleExistsError,
    AttachmentNotFoundError, AttachmentExistsError,
)
from .word_list_port import WordListPort
from .export_port import ExportPort, ExportError
from .definition_port import DefinitionProviderPort, DefinitionNotFound
from .summary_provider_port import SummaryProviderPort
from .import_port import ImportPort, PuzzleImportError
from .grid_generator_port import GridGeneratorPort
from .file_port import FilePort, FileUnavailableError, PathNotAllowedError

__all__ = [
    "PersistencePort",
    "PersistenceError",
    "PuzzleNotFoundError",
    "PuzzleExistsError",
    "WordListPort",
    "ExportPort",
    "ExportError",
    "DefinitionProviderPort",
    "DefinitionNotFound",
    "SummaryProviderPort",
    "ImportPort",
    "PuzzleImportError",
    "GridGeneratorPort",
    "AttachmentNotFoundError",
    "AttachmentExistsError",
    "FilePort",
    "FileUnavailableError",
    "PathNotAllowedError",
]

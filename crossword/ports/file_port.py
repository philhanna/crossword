"""
File Port - reading and writing the user's own files.

Every path is checked by the implementation before it is touched.
"""

from abc import ABC, abstractmethod


class PathNotAllowedError(ValueError):
    """The path is one the app refuses to read or write"""
    pass


class FileUnavailableError(Exception):
    """The file cannot be read or written; the message says why"""
    pass


class FilePort(ABC):

    @abstractmethod
    def normalize(self, path: str) -> str:
        """Return the full form of an allowed path, or raise PathNotAllowedError."""

    @abstractmethod
    def exists(self, path: str) -> bool:
        """True if something is already at this path."""

    @abstractmethod
    def read(self, path: str, limit: int | None = None) -> bytes:
        """
        Return the file's contents.

        Raises FileUnavailableError if it is missing, unreadable or longer
        than limit bytes, and PathNotAllowedError for a refused path.
        """

    @abstractmethod
    def write(self, path: str, data: bytes) -> None:
        """Replace the file's contents, leaving the old file intact on failure."""

    @abstractmethod
    def delete(self, path: str) -> None:
        """Remove the file. A link is removed, not what it leads to."""

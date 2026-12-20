"""
LocalFileAdapter - the File Port on the server's own file system.

Only files inside the home folder, and not under a hidden name, may be
touched: paths arrive in HTTP requests.
"""

import os
import tempfile
from pathlib import Path

from crossword.ports.file_port import FilePort, FileUnavailableError, PathNotAllowedError


class LocalFileAdapter(FilePort):

    def __init__(self, home: str | None = None):
        self._home = home

    def normalize(self, path: str) -> str:
        path = (path or "").strip()
        if not path:
            raise PathNotAllowedError("Enter the path of a file")
        if path == "~" or path.startswith("~/"):
            path = self.home + path[1:]
        if not os.path.isabs(path):
            raise PathNotAllowedError("Enter a full path, or one starting with ~/")
        path = os.path.normpath(path)
        self._checked(path)
        return path

    def exists(self, path: str) -> bool:
        return os.path.exists(self._checked(path))

    def read(self, path: str, limit: int | None = None) -> bytes:
        real = self._checked(path)

        # Anything but a regular file (a folder, a pipe) is not read
        if not os.path.isfile(real):
            raise FileUnavailableError(f"File not found: {path}")
        try:
            with open(real, "rb") as f:
                data = f.read() if limit is None else f.read(limit + 1)
        except OSError as e:
            raise FileUnavailableError(f"Cannot read {path}: {e.strerror}")
        if limit is not None and len(data) > limit:
            raise FileUnavailableError(
                f"File is larger than {limit // (1024 * 1024)} MB: {path}")
        return data

    def write(self, path: str, data: bytes) -> None:
        real = self._checked(path)
        folder = os.path.dirname(real)
        if not os.path.isdir(folder):
            raise FileUnavailableError(f"Folder not found: {os.path.dirname(path)}")
        if os.path.exists(real) and not os.path.isfile(real):
            raise FileUnavailableError(f"Not a file: {path}")
        temp_name = None
        try:
            mode = os.stat(real).st_mode & 0o777 if os.path.exists(real) else 0o644
            handle, temp_name = tempfile.mkstemp(dir=folder, prefix=".crossword-")
            with os.fdopen(handle, "wb") as f:
                f.write(data)
            os.chmod(temp_name, mode)
            os.replace(temp_name, real)
        except OSError as e:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)
            raise FileUnavailableError(f"Cannot write {path}: {e.strerror}")

    def delete(self, path: str) -> None:
        self._checked(path)
        try:
            os.unlink(path)
        except OSError as e:
            raise FileUnavailableError(f"Cannot delete {path}: {e.strerror}")

    @property
    def home(self) -> str:
        return self._home or str(Path.home())

    def _checked(self, path: str) -> str:
        """Return the path with links resolved, or refuse it."""
        real = os.path.realpath(path)
        real_home = os.path.realpath(self.home)
        if not Path(real).is_relative_to(real_home):
            raise PathNotAllowedError(f"File must be inside your home folder: {path}")

        # Check the name as given as well as where it leads
        for candidate, root in ((path, self.home), (path, real_home), (real, real_home)):
            candidate = Path(candidate)
            if candidate.is_relative_to(root):
                parts = candidate.relative_to(root).parts
                if any(part.startswith(".") for part in parts):
                    raise PathNotAllowedError(f"Hidden files and folders are not allowed: {path}")
        return real

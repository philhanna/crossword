"""
AttachmentUseCases - files linked to a puzzle, with every changed version kept.

The database keeps the files. One can be checked out to disk to work on, and
checked in again, which removes it from disk. While it is out, syncing
stores a zipped copy whenever its contents differ from the latest one.
"""

import hashlib
import io
import os
import zipfile

from crossword.domain.attachment import Attachment
from crossword.ports.file_port import FilePort, FileUnavailableError, PathNotAllowedError
from crossword.ports.persistence_port import PersistencePort

MAX_SIZE = 5 * 1024 * 1024


class AttachmentUseCases:

    def __init__(self, persistence: PersistencePort, files: FilePort):
        self.persistence = persistence
        self.files = files

    def attach(self, user_id: int, puzzle: str, path: str) -> dict:
        """Link a file to a puzzle and store its first version."""
        self._require_saved(puzzle)
        path = self.files.normalize(path)
        data = self._read_or_reject(path)
        name = os.path.basename(path)
        attachment = self.persistence.add_attachment(
            user_id, puzzle, name, path, *self._pack(name, data))
        return self._describe(attachment)

    def list_attachments(self, user_id: int, puzzle: str) -> list[dict]:
        """Each attachment with its status. Stores nothing."""
        self._require_saved(puzzle)
        return [self._describe(a) for a in self.persistence.list_attachments(user_id, puzzle)]

    def sync(self, user_id: int, puzzle: str) -> list[dict]:
        """Store a new version of every changed file and report on each one."""
        self._require_saved(puzzle)
        return [self._sync_one(a) for a in self.persistence.list_attachments(user_id, puzzle)]

    def check_in(self, user_id: int, puzzle: str, attachment_id: int) -> dict:
        """
        Store a checked-out file and then delete it from disk.

        The file is deleted only once the stored copy has been read back and
        found to match what is on disk at that moment.
        """
        self._require_saved(puzzle)
        attachment = self.persistence.get_attachment(user_id, puzzle, attachment_id)
        data = self._read_or_reject(attachment.path)
        self.persistence.add_version_if_changed(
            attachment_id, *self._pack(attachment.name, data))
        latest = self.persistence.list_attachment_versions(attachment_id)[0]
        stored = self._unpack(
            self.persistence.get_attachment_content(attachment_id, latest.id))
        if stored != data or self._read_or_reject(attachment.path) != data:
            raise ValueError(f"{attachment.name} changed while being checked in; try again")
        try:
            self.files.delete(attachment.path)
        except FileUnavailableError as e:
            raise ValueError(str(e))
        return self._describe(attachment)

    def relink(self, user_id: int, puzzle: str, attachment_id: int, path: str) -> dict:
        """
        Point an attachment at another path, keeping its versions.

        Nothing need be there yet: the path is then where check out will write.
        """
        self._require_saved(puzzle)
        path = self.files.normalize(path)
        data = self._read_or_reject(path) if self.files.exists(path) else None
        name = os.path.basename(path)
        self.persistence.update_attachment(user_id, puzzle, attachment_id, name, path)
        if data is not None:
            self.persistence.add_version_if_changed(attachment_id, *self._pack(name, data))
        return self._describe(Attachment(attachment_id, name, path))

    def remove(self, user_id: int, puzzle: str, attachment_id: int) -> None:
        """Delete an attachment and its versions. The file is left alone."""
        self._require_saved(puzzle)
        self.persistence.delete_attachment(user_id, puzzle, attachment_id)

    def list_versions(self, user_id: int, puzzle: str, attachment_id: int) -> list[dict]:
        """An attachment's versions, newest first."""
        self._require_saved(puzzle)
        self.persistence.get_attachment(user_id, puzzle, attachment_id)
        return [
            {"id": v.id, "size": v.size, "stored_at": v.stored_at}
            for v in self.persistence.list_attachment_versions(attachment_id)
        ]

    def restore(self, user_id: int, puzzle: str, attachment_id: int,
                version_id: int | None = None, path: str | None = None, overwrite: bool = False) -> dict:
        """
        Write a stored version to disk; with no version_id, the latest one,
        which is how a file is checked out.

        If that would replace different contents and overwrite is False,
        nothing is written and the result has needs_confirm set, with
        'stored' saying whether the current contents are already kept.
        """
        self._require_saved(puzzle)
        attachment = self.persistence.get_attachment(user_id, puzzle, attachment_id)
        if version_id is None:
            version_id = self.persistence.list_attachment_versions(attachment_id)[0].id
        data = self._unpack(
            self.persistence.get_attachment_content(attachment_id, version_id))
        target = self.files.normalize(path or attachment.path)
        try:
            if not overwrite and self.files.exists(target):
                current = self.files.read(target)
                if current != data:
                    digest = self._digest(current)
                    versions = self.persistence.list_attachment_versions(attachment_id)
                    return {
                        "needs_confirm": True,
                        "stored": any(v.sha256 == digest for v in versions),
                        "path": target,
                    }
            self.files.write(target, data)
        except FileUnavailableError as e:
            raise ValueError(str(e))
        return {"needs_confirm": False, "path": target}

    def copy_links(self, user_id: int, source: str, target: str) -> None:
        """Give target the same links as source, each with its latest version."""
        for attachment in self.persistence.list_attachments(user_id, source):
            latest = self.persistence.list_attachment_versions(attachment.id)[0]
            content = self.persistence.get_attachment_content(attachment.id, latest.id)
            self.persistence.add_attachment(
                user_id, target, attachment.name, attachment.path,
                content, latest.sha256, latest.size)

    def _require_saved(self, puzzle: str) -> None:
        """Working copies and never-saved puzzles cannot have attachments."""
        if puzzle.startswith("__"):
            raise ValueError("Save the puzzle before attaching files to it")

    def _read_or_reject(self, path: str) -> bytes:
        """Read a file the user has just named; failing is their error to fix."""
        try:
            return self.files.read(path, MAX_SIZE)
        except FileUnavailableError as e:
            raise ValueError(str(e))

    def _pack(self, name: str, data: bytes) -> tuple[bytes, str, int]:
        """The stored form of a version: zipped contents, fingerprint and size."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(name, data)
        return buffer.getvalue(), self._digest(data), len(data)

    def _describe(self, attachment: Attachment) -> dict:
        latest = self.persistence.list_attachment_versions(attachment.id)[0]
        detail = None
        try:
            data = self._read_if_present(attachment.path)
            if data is None:
                status = "stored"
            elif self._digest(data) == latest.sha256:
                status = "checked_out"
            else:
                status = "changed"
        except (FileUnavailableError, PathNotAllowedError) as e:
            status, detail = "unreadable", str(e)
        return {
            "id": attachment.id,
            "name": attachment.name,
            "path": attachment.path,
            "status": status,
            "stored_at": latest.stored_at,
            "detail": detail,
        }

    def _sync_one(self, attachment: Attachment) -> dict:
        result = {"id": attachment.id, "name": attachment.name, "detail": None}
        try:
            data = self._read_if_present(attachment.path)
        except (FileUnavailableError, PathNotAllowedError) as e:
            return {**result, "result": "unreadable", "detail": str(e)}
        if data is None:
            return {**result, "result": "checked_in"}
        stored = self.persistence.add_version_if_changed(
            attachment.id, *self._pack(attachment.name, data))
        return {**result, "result": "stored" if stored else "unchanged"}

    def _read_if_present(self, path: str) -> bytes | None:
        """The file's contents, or None when it is not on disk."""
        if not self.files.exists(path):
            return None
        return self.files.read(path, MAX_SIZE)

    def _unpack(self, content: bytes) -> bytes:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            return archive.read(archive.namelist()[0])

    def _digest(self, data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

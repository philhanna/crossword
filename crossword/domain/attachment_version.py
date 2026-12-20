"""One stored copy of an attachment's contents."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AttachmentVersion:
    id: int

    # SHA-256 and size of the unzipped contents
    sha256: str
    size: int
    stored_at: str

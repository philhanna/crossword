"""A file linked to a puzzle for reference while it is being constructed."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Attachment:
    id: int
    name: str
    path: str

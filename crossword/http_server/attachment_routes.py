"""
Attachment routes — files linked to a puzzle.

These read and write files on the server's computer, so unlike the rest of
the API they refuse requests made by other web sites.
"""

from contextlib import contextmanager
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Request

from crossword.http_server.dependencies import Container, UserId
from crossword.http_server.errors import ApiError, puzzle_errors
from crossword.http_server.schemas import AttachmentPathBody, RestoreAttachmentBody
from crossword.ports.persistence_port import AttachmentExistsError, AttachmentNotFoundError

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def require_same_origin(request: Request, app: Container) -> None:
    """
    Refuse another site's page, and any host name but our own.

    The host check stops a foreign name that has been pointed at this
    machine from passing as the same origin.
    """
    host = request.headers.get("host", "")
    allowed = LOCAL_HOSTS | {app.config.get("host")}
    if urlsplit(f"//{host}").hostname not in allowed:
        raise ApiError(403, f"Attachments are not available through the host name {host!r}")
    origin = request.headers.get("origin")
    if origin is not None and urlsplit(origin).netloc != host:
        raise ApiError(403, "Attachments are not available to other web sites")


router = APIRouter(
    prefix="/api/puzzles/{name}/attachments",
    tags=["attachments"],
    dependencies=[Depends(require_same_origin)],
)


@router.get("")
def list_attachments(name: str, app: Container, user_id: UserId):
    """List a puzzle's attachments and whether each file matches what is stored."""
    with _attachment_errors(name):
        attachments = app.attachment_uc.list_attachments(user_id, name)
    return {"attachments": attachments}


@router.post("")
def attach_file(name: str, body: AttachmentPathBody, app: Container, user_id: UserId):
    """Link a file to a puzzle and store its first version."""
    with _attachment_errors(name):
        return app.attachment_uc.attach(user_id, name, body.path)


@router.post("/sync")
def sync_attachments(name: str, app: Container, user_id: UserId):
    """Store a new version of every attached file that has changed."""
    with _attachment_errors(name):
        results = app.attachment_uc.sync(user_id, name)
    return {"results": results}


@router.post("/{attachment_id}/checkin")
def check_in_attachment(name: str, attachment_id: int, app: Container, user_id: UserId):
    """Store a checked-out file and delete it from disk."""
    with _attachment_errors(name):
        return app.attachment_uc.check_in(user_id, name, attachment_id)


@router.put("/{attachment_id}/path")
def relink_attachment(name: str, attachment_id: int, body: AttachmentPathBody,
                      app: Container, user_id: UserId):
    """Point an attachment at another path, keeping its versions."""
    with _attachment_errors(name):
        return app.attachment_uc.relink(user_id, name, attachment_id, body.path)


@router.delete("/{attachment_id}")
def remove_attachment(name: str, attachment_id: int, app: Container, user_id: UserId):
    """Delete an attachment and its stored versions, leaving the file alone."""
    with _attachment_errors(name):
        app.attachment_uc.remove(user_id, name, attachment_id)
    return {"status": "deleted"}


@router.get("/{attachment_id}/versions")
def list_attachment_versions(name: str, attachment_id: int, app: Container, user_id: UserId):
    """List an attachment's stored versions, newest first."""
    with _attachment_errors(name):
        versions = app.attachment_uc.list_versions(user_id, name, attachment_id)
    return {"versions": versions}


@router.post("/{attachment_id}/restore")
def restore_attachment(name: str, attachment_id: int, body: RestoreAttachmentBody,
                       app: Container, user_id: UserId):
    """Write a stored version to disk, asking before replacing different contents."""
    with _attachment_errors(name):
        return app.attachment_uc.restore(
            user_id, name, attachment_id, body.version_id,
            path=body.path, overwrite=body.overwrite)


@contextmanager
def _attachment_errors(name: str):
    with puzzle_errors(name):
        try:
            yield
        except AttachmentNotFoundError as e:
            raise ApiError(404, str(e))
        except AttachmentExistsError as e:
            raise ApiError(409, str(e))

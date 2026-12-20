"""Attachments, with a real in-memory database and a real temporary home."""

import pytest

from crossword.adapters.local_file_adapter import LocalFileAdapter
from crossword.adapters.sqlite_persistence_adapter import SQLitePersistenceAdapter
from crossword.ports.persistence_port import (
    AttachmentExistsError, AttachmentNotFoundError, PuzzleNotFoundError,
)
from crossword.tests import TestPuzzle
from crossword.use_cases.attachment_use_cases import MAX_SIZE, AttachmentUseCases


@pytest.fixture
def persistence():
    adapter = SQLitePersistenceAdapter(":memory:")
    adapter.save_puzzle(1, "one", TestPuzzle.create_puzzle())
    adapter.save_puzzle(1, "two", TestPuzzle.create_puzzle())
    return adapter


@pytest.fixture
def uc(persistence, tmp_path):
    return AttachmentUseCases(persistence, LocalFileAdapter(str(tmp_path)))


@pytest.fixture
def notes(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_bytes(b"first")
    return path


def versions(uc, attachment, puzzle="one"):
    return uc.list_versions(1, puzzle, attachment["id"])


def test_attach_stores_the_first_version(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    assert attached["name"] == "notes.txt"
    assert attached["status"] == "checked_out"
    assert [v["size"] for v in versions(uc, attached)] == [5]


def test_sync_stores_only_changes(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    assert uc.sync(1, "one")[0]["result"] == "unchanged"
    notes.write_bytes(b"second!")
    assert uc.list_attachments(1, "one")[0]["status"] == "changed"
    assert uc.sync(1, "one")[0]["result"] == "stored"
    assert [v["size"] for v in versions(uc, attached)] == [7, 5]


def test_oversized_file_keeps_its_versions(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    notes.write_bytes(b"x" * (MAX_SIZE + 1))
    assert uc.sync(1, "one")[0]["result"] == "unreadable"
    assert uc.list_attachments(1, "one")[0]["status"] == "unreadable"
    with pytest.raises(ValueError):
        uc.check_in(1, "one", attached["id"])
    assert notes.exists()
    assert len(versions(uc, attached)) == 1


def test_check_in_then_check_out(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    notes.write_bytes(b"latest")

    assert uc.check_in(1, "one", attached["id"])["status"] == "stored"
    assert not notes.exists()
    assert uc.sync(1, "one")[0]["result"] == "checked_in"
    assert len(versions(uc, attached)) == 2

    assert not uc.restore(1, "one", attached["id"])["needs_confirm"]
    assert notes.read_bytes() == b"latest"


def test_check_in_keeps_the_file_if_it_changes_meanwhile(uc, notes, monkeypatch):
    attached = uc.attach(1, "one", str(notes))
    store = uc.persistence.add_version_if_changed

    def store_then_edit(*args):
        result = store(*args)
        notes.write_bytes(b"edited meanwhile")
        return result

    monkeypatch.setattr(uc.persistence, "add_version_if_changed", store_then_edit)
    with pytest.raises(ValueError):
        uc.check_in(1, "one", attached["id"])
    assert notes.read_bytes() == b"edited meanwhile"


def test_relink_to_a_path_with_nothing_there(uc, notes, tmp_path):
    attached = uc.attach(1, "one", str(notes))
    result = uc.relink(1, "one", attached["id"], str(tmp_path / "later.txt"))
    assert result["status"] == "stored"
    assert len(versions(uc, attached)) == 1


def test_attach_refusals(uc, notes, tmp_path):
    uc.attach(1, "one", str(notes))
    with pytest.raises(AttachmentExistsError):
        uc.attach(1, "one", str(notes))
    with pytest.raises(ValueError):
        uc.attach(1, "one", str(tmp_path / "absent"))
    with pytest.raises(ValueError):
        uc.attach(1, "__wc__one__1234", str(notes))
    with pytest.raises(PuzzleNotFoundError):
        uc.attach(1, "nope", str(notes))


def test_attachment_belongs_to_its_puzzle(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    with pytest.raises(AttachmentNotFoundError):
        uc.list_versions(1, "two", attached["id"])
    with pytest.raises(AttachmentNotFoundError):
        uc.remove(2, "one", attached["id"])


def test_restore_asks_before_losing_contents(uc, notes):
    attached = uc.attach(1, "one", str(notes))
    version = versions(uc, attached)[0]["id"]
    notes.write_bytes(b"not stored")

    result = uc.restore(1, "one", attached["id"], version)
    assert result["needs_confirm"] and not result["stored"]
    assert notes.read_bytes() == b"not stored"

    uc.sync(1, "one")
    assert uc.restore(1, "one", attached["id"], version)["stored"]

    uc.restore(1, "one", attached["id"], version, overwrite=True)
    assert notes.read_bytes() == b"first"
    assert uc.sync(1, "one")[0]["result"] == "stored"


def test_restore_elsewhere(uc, notes, tmp_path):
    attached = uc.attach(1, "one", str(notes))
    version = versions(uc, attached)[0]["id"]
    uc.restore(1, "one", attached["id"], version, path=str(tmp_path / "copy.txt"))
    assert (tmp_path / "copy.txt").read_bytes() == b"first"


def test_relink_keeps_versions(uc, notes, tmp_path):
    attached = uc.attach(1, "one", str(notes))
    moved = tmp_path / "moved.txt"
    moved.write_bytes(b"second")
    assert uc.relink(1, "one", attached["id"], str(moved))["name"] == "moved.txt"
    assert len(versions(uc, attached)) == 2


def test_copy_links_takes_only_the_latest_version(uc, notes):
    uc.attach(1, "one", str(notes))
    notes.write_bytes(b"second")
    uc.sync(1, "one")
    uc.copy_links(1, "one", "two")
    copied = uc.list_attachments(1, "two")[0]
    assert copied["status"] == "checked_out"
    assert len(versions(uc, copied, "two")) == 1


def test_removing_and_deleting_remove_versions(uc, persistence, notes):
    attached = uc.attach(1, "one", str(notes))
    uc.remove(1, "one", attached["id"])
    uc.attach(1, "two", str(notes))
    persistence.delete_puzzle(1, "two")
    for table in ("puzzle_attachments", "puzzle_attachment_versions"):
        assert persistence.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] == 0
    assert notes.exists()


def test_rename_keeps_attachments(uc, persistence, notes):
    uc.attach(1, "one", str(notes))
    persistence.rename_puzzle(1, "one", "renamed")
    assert len(uc.list_attachments(1, "renamed")) == 1

import os

import pytest

from crossword.adapters.local_file_adapter import LocalFileAdapter
from crossword.ports.file_port import FileUnavailableError, PathNotAllowedError


@pytest.fixture
def home(tmp_path):
    folder = tmp_path / "home"
    folder.mkdir()
    return folder


@pytest.fixture
def files(home):
    return LocalFileAdapter(str(home))


def test_tilde_means_home(files, home):
    assert files.normalize("~/notes.txt") == str(home / "notes.txt")


def test_read_and_write(files, home):
    path = str(home / "notes.txt")
    files.write(path, b"one")
    files.write(path, b"two")
    assert files.read(path) == b"two"
    assert os.listdir(home) == ["notes.txt"]


def test_write_keeps_the_file_mode(files, home):
    path = home / "notes.txt"
    path.write_bytes(b"one")
    path.chmod(0o600)
    files.write(str(path), b"two")
    assert path.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("path", [
    "", "notes.txt", "/etc/passwd", "~/../outside.txt",
    "~/.ssh/id_rsa", "~/folder/.hidden",
])
def test_refused_paths(files, path):
    with pytest.raises(PathNotAllowedError):
        files.normalize(path)


def test_link_leading_outside_home_is_refused(files, home, tmp_path):
    (tmp_path / "secret").write_text("x")
    (home / "link").symlink_to(tmp_path / "secret")
    with pytest.raises(PathNotAllowedError):
        files.read(str(home / "link"))


def test_link_leading_to_hidden_file_is_refused(files, home):
    (home / ".secret").write_text("x")
    (home / "link").symlink_to(home / ".secret")
    with pytest.raises(PathNotAllowedError):
        files.read(str(home / "link"))


def test_missing_folder_and_oversized_files(files, home):
    (home / "big").write_bytes(b"12345")
    with pytest.raises(FileUnavailableError):
        files.read(str(home / "big"), limit=4)
    with pytest.raises(FileUnavailableError):
        files.read(str(home / "absent"))
    with pytest.raises(FileUnavailableError):
        files.read(str(home))
    with pytest.raises(FileUnavailableError):
        files.write(str(home / "no" / "file"), b"x")


def test_delete_removes_a_link_not_its_target(files, home):
    (home / "real").write_text("x")
    (home / "link").symlink_to(home / "real")
    files.delete(str(home / "link"))
    assert os.listdir(home) == ["real"]

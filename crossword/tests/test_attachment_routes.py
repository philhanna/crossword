from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from crossword.http_server.main import create_app
from crossword.ports.persistence_port import AttachmentExistsError, AttachmentNotFoundError

URL = "/api/puzzles/one/attachments"


@pytest.fixture
def container():
    container = Mock()
    container.config = {"host": "localhost"}
    container.attachment_uc.list_attachments.return_value = []
    return container


@pytest.fixture
def client(container):
    return TestClient(create_app(container=container), base_url="http://localhost:5000")


@pytest.mark.parametrize("headers", [
    {}, {"origin": "http://localhost:5000"},
])
def test_own_pages_are_served(client, headers):
    assert client.get(URL, headers=headers).status_code == 200


@pytest.mark.parametrize("headers", [
    {"origin": "http://evil.example"},
    {"origin": "null"},
    {"origin": "http://localhost:8000"},
    {"host": "evil.example", "origin": "http://evil.example"},
])
def test_other_sites_are_refused(client, container, headers):
    response = client.post(URL, json={"path": "~/x"}, headers=headers)
    assert response.status_code == 403
    container.attachment_uc.attach.assert_not_called()


@pytest.mark.parametrize("error, status", [
    (AttachmentNotFoundError("gone"), 404),
    (AttachmentExistsError("taken"), 409),
    (ValueError("refused"), 400),
])
def test_errors(client, container, error, status):
    container.attachment_uc.attach.side_effect = error
    response = client.post(URL, json={"path": "~/x"})
    assert response.status_code == status
    assert response.json() == {"error": str(error)}


@pytest.mark.parametrize("existing, copied", [([], True), (["two"], False)])
def test_save_as_copies_links_only_to_a_new_puzzle(client, container, existing, copied):
    container.puzzle_uc.list_puzzles.return_value = existing
    puzzle = Mock()
    container.puzzle_uc.copy_puzzle.return_value = puzzle
    body = {"new_name": "two", "comment": "c", "attachments_from": "one"}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("crossword.http_server.puzzle_routes.puzzle_response", lambda p: {})
        assert client.post("/api/puzzles/__wc__one/copy", json=body).status_code == 200
    assert container.attachment_uc.copy_links.called == copied

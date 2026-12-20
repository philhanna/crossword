"""The Files tab, and the syncing that opening and saving trigger."""

from playwright.sync_api import expect

from crossword.tests.frontend.helpers import (
    answer_input_box, confirm_message_box, expect_message, menu, open_from_dashboard,
)


def versions_of(api, name):
    attached = api.call("GET", f"/api/puzzles/{name}/attachments")["attachments"][0]
    path = f"/api/puzzles/{name}/attachments/{attached['id']}/versions"
    return api.call("GET", path)["versions"]


def test_attach_save_restore_and_remove(app_page, api, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    notes = tmp_path / "notes.txt"
    notes.write_text("first")
    page = app_page
    api.create_puzzle("five")
    page.reload()
    open_from_dashboard(page, "five")

    page.locator(".sidebar-tab", has_text="Files").click()
    page.locator("[data-action=files-attach]").click()
    answer_input_box(page, "~/notes.txt")
    expect(page.locator(".files-status")).to_have_text("Checked out")

    # Saving an unchanged puzzle still picks up the changed file
    notes.write_text("second")
    page.locator(".ab-btn", has_text="Save").click()
    expect_message(page, "Stored a new version of notes.txt.")
    assert len(versions_of(api, "five")) == 2

    page.locator("[data-action=files-versions]").click()
    page.locator("[data-action=files-restore]").nth(1).click()
    confirm_message_box(page)
    expect_message(page, "Restored to")
    assert notes.read_text() == "first"

    page.locator("[data-action=files-remove]").click()
    confirm_message_box(page)
    expect(page.locator(".files-item")).to_have_count(0)


def test_check_in_and_check_out(app_page, api, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    notes = tmp_path / "notes.txt"
    notes.write_text("first")
    api.create_puzzle("five")
    api.call("POST", "/api/puzzles/five/attachments", {"path": "~/notes.txt"})
    page = app_page
    page.reload()
    open_from_dashboard(page, "five")
    page.locator(".sidebar-tab", has_text="Files").click()

    page.locator("[data-action=files-check-in]").click()
    expect(page.locator(".files-status")).to_have_text("Stored")
    assert not notes.exists()

    page.locator(".ab-btn", has_text="Close").click()
    expect(page.locator(".dash")).to_be_visible()
    open_from_dashboard(page, "five")
    page.locator(".sidebar-tab", has_text="Files").click()
    page.locator("[data-action=files-check-out]").click()
    expect(page.locator(".files-status")).to_have_text("Checked out")
    assert notes.read_text() == "first"


def test_save_as_takes_the_links(app_page, api, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / "notes.txt").write_text("first")
    api.create_puzzle("five")
    api.call("POST", "/api/puzzles/five/attachments", {"path": "~/notes.txt"})
    page = app_page
    page.reload()
    open_from_dashboard(page, "five")

    menu(page, "Puzzle", "#menu-puzzle-save-as")
    answer_input_box(page, "six", "Copied")
    expect_message(page, 'Puzzle saved as "six".')
    assert len(versions_of(api, "six")) == 1


def test_new_puzzle_does_not_try_to_sync(app_page):
    page = app_page
    requested = []
    page.on("request", lambda r: requested.append(r.url))

    menu(page, "Puzzle", "#menu-puzzle-new")
    answer_input_box(page, "5", "")
    page.locator("#puzzle-svg").wait_for()
    page.wait_for_timeout(300)

    assert not [url for url in requested if "/attachments" in url]

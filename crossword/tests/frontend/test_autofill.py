"""Autofill: filling blanks from the word list, all or an area, and undoing it."""

from playwright.sync_api import expect

from crossword.tests.frontend.helpers import (
    cell_point, click_cell, double_click_cell, expect_message, grid_letters,
    open_from_dashboard,
)


def open_empty(page, api):
    api.create_puzzle("five")
    page.reload()
    open_from_dashboard(page, "five")


def choose_autofill(page, item):
    """Pick an item from the Autofill button's menu."""
    page.locator("#puzzle-autofill-btn").click()
    page.locator(".context-menu-item", has_text=item).click()


def drag_area(page, first, last):
    """Drag from one cell to another, each given as (row, col) from 0."""
    page.mouse.move(*cell_point(page, *first))
    page.mouse.down()
    page.mouse.move(*cell_point(page, *last), steps=5)
    page.mouse.up()


def filled_squares(page):
    return {(r, c)
            for r, row in enumerate(grid_letters(page, 5))
            for c, letter in enumerate(row) if letter != "."}


def start_area_fill(page, api):
    """Open an empty puzzle and choose the top left square as the area."""
    open_empty(page, api)
    choose_autofill(page, "Selected area")
    drag_area(page, (0, 0), (0, 0))


def test_area_fill_fills_exactly_the_shaded_squares(app_page, api):
    page = app_page
    start_area_fill(page, api)
    expect(page.locator(".area-cell")).to_have_count(1)
    # The rest of 1-Across and 1-Down
    expect(page.locator(".area-spill")).to_have_count(8)

    page.locator("#puzzle-area-fill-btn").click()

    expect_message(page, "Area filled")
    assert filled_squares(page) == {(0, c) for c in range(5)} | {(r, 0) for r in range(5)}
    expect(page.locator(".area-cell, .area-spill")).to_have_count(9)


def test_try_again_refills_and_one_undo_removes_it(app_page, api):
    page = app_page
    start_area_fill(page, api)
    page.locator("#puzzle-area-fill-btn").click()
    expect_message(page, "Area filled")

    with page.expect_response("**/autofill"):
        page.locator("#puzzle-area-fill-btn").click()
    expect(page.locator("#puzzle-area-fill-btn")).to_contain_text("Try again")
    expect_message(page, "Area filled")
    assert len(filled_squares(page)) == 9

    page.locator("#puzzle-undo-btn").click()
    expect(page.locator("#puzzle-area-fill-btn")).to_have_count(0)
    expect(page.locator("#area-layer")).to_have_count(0)
    expect(page.locator("#puzzle-svg text[font-size='16']")).to_have_count(0)


def test_escape_leaves_area_mode_and_keeps_the_letters(app_page, api):
    page = app_page
    start_area_fill(page, api)
    page.locator("#puzzle-area-fill-btn").click()
    expect_message(page, "Area filled")

    page.keyboard.press("Escape")

    expect(page.locator("#puzzle-autofill-btn")).to_be_visible()
    expect(page.locator("#area-layer")).to_have_count(0)
    assert len(filled_squares(page)) == 9


def test_autofill_fills_the_grid_and_undo_empties_it(app_page, api):
    page = app_page
    open_empty(page, api)
    assert set("".join(grid_letters(page, 5))) == {"."}

    choose_autofill(page, "Whole puzzle")
    expect(page.locator("#ml-text")).to_contain_text("Autofill complete")
    assert "." not in "".join(grid_letters(page, 5))

    page.locator("#puzzle-undo-btn").click()
    expect(page.locator("#ml-text")).not_to_contain_text("Autofill complete")
    assert set("".join(grid_letters(page, 5))) == {"."}


def test_selected_area_works_while_the_word_editor_is_open(app_page, api):
    page = app_page
    open_empty(page, api)
    click_cell(page, 2, 2)
    expect(page.locator("#puzzle-autofill-btn")).to_be_enabled()

    choose_autofill(page, "Selected area")
    expect(page.locator("#puzzle-area-fill-btn")).to_be_visible()
    drag_area(page, (3, 3), (4, 4))

    expect(page.locator(".area-cell")).to_have_count(4)


def test_whole_puzzle_autofill_works_while_the_word_editor_is_open(app_page, api):
    page = app_page
    open_empty(page, api)
    double_click_cell(page, 0, 0)

    choose_autofill(page, "Whole puzzle")

    expect_message(page, "Autofill complete")
    assert "." not in "".join(grid_letters(page, 5))


def test_selected_area_after_suggestions_are_listed(app_page, api):
    page = app_page
    open_empty(page, api)
    click_cell(page, 0, 0)
    page.locator("#we-text").fill("CRE..")
    page.keyboard.press("Enter")
    expect(page.locator("#we-suggestion-list li").first).to_be_visible()

    choose_autofill(page, "Selected area")
    expect(page.locator("#puzzle-area-fill-btn")).to_be_visible()
    drag_area(page, (3, 3), (4, 4))

    expect(page.locator(".area-cell")).to_have_count(4)


def test_minimum_score_override_shows_in_the_autofill_menu(app_page, api):
    page = app_page
    open_empty(page, api)
    choose_autofill(page, "Minimum score")

    page.locator("#ib-input").fill("25")
    page.locator("#ib-ok").click()

    page.locator("#puzzle-autofill-btn").click()
    expect(page.locator(".context-menu-item", has_text="Minimum score")).to_contain_text("25, default")

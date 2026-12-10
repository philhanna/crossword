# crossword.http_server.puzzle_response
"""
Serialization of a Puzzle into the JSON body the puzzle API returns.
"""


def puzzle_response(puzzle):
    """Build the standard puzzle API response dict from a Puzzle object."""
    grid_cells = [False] * (puzzle.n * puzzle.n)
    for r, c in puzzle.black_cells:
        grid_cells[_cell_index(puzzle, r, c)] = True

    puzzle_cells = {}
    words = []

    for direction, words_by_seq in (("across", puzzle.across_words),
                                    ("down", puzzle.down_words)):
        for seq, word in sorted(words_by_seq.items()):
            cells_list = list(word.cell_iterator())
            text = word.get_text()
            words.append({
                "seq": seq,
                "direction": direction,
                "answer": text,
                "clue": word.get_clue() or "",
                "locked": word.is_locked(),
                "cells": cells_list,
            })
            for idx, (r, c) in enumerate(cells_list):
                cell = puzzle_cells.setdefault(_cell_index(puzzle, r, c), {})
                letter = text[idx] if text and idx < len(text) else None
                if letter and letter.strip():
                    cell["letter"] = letter
                if idx == 0:
                    cell["number"] = seq

    for r, c in puzzle.circled_cells:
        puzzle_cells.setdefault(_cell_index(puzzle, r, c), {})["circled"] = True

    grid_mode = puzzle.last_mode == "grid"
    return {
        "grid": {"size": puzzle.n, "cells": grid_cells},
        "puzzle": {"title": puzzle.title or "", "cells": puzzle_cells, "words": words},
        "mode": puzzle.last_mode,
        "grid_can_undo": bool(puzzle.grid_undo_stack),
        "grid_can_redo": bool(puzzle.grid_redo_stack),
        "puzzle_can_undo": bool(puzzle.undo_stack),
        "puzzle_can_redo": bool(puzzle.redo_stack),
        "can_undo": bool(puzzle.grid_undo_stack if grid_mode else puzzle.undo_stack),
        "can_redo": bool(puzzle.grid_redo_stack if grid_mode else puzzle.redo_stack),
    }


def _cell_index(puzzle, r: int, c: int) -> int:
    """Convert one-based (row, column) to the zero-based index the frontend uses."""
    return (r - 1) * puzzle.n + (c - 1)

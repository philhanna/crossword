# crossword.adapters.solved_pdf_export_adapter
from crossword import Puzzle, PuzzleToSVG
from crossword.adapters.clue_sheet_pdf_adapter import ClueSheetPdfAdapter


class SolvedPdfExportAdapter(ClueSheetPdfAdapter):
    """
    Exports a puzzle to a solved PDF (filled-in grid + clues).
    """

    _label = "Solved"

    def export_puzzle_to_solved_pdf(self, puzzle: Puzzle) -> bytes:
        return self._export(puzzle)

    def _grid_svg(self, puzzle: Puzzle) -> str:
        return PuzzleToSVG(puzzle).generate_xml()

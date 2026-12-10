# crossword.adapters.solver_pdf_export_adapter
from crossword import Puzzle, GridToSVG
from crossword.adapters.clue_sheet_pdf_adapter import ClueSheetPdfAdapter


class SolverPdfExportAdapter(ClueSheetPdfAdapter):
    """
    Exports a puzzle to a compact solver PDF (empty grid + clues).
    """

    _label = "Solver"

    def export_puzzle_to_solver_pdf(self, puzzle: Puzzle) -> bytes:
        return self._export(puzzle)

    def _grid_svg(self, puzzle: Puzzle) -> str:
        return GridToSVG(puzzle.grid, circled_cells=puzzle.circled_cells).generate_xml()

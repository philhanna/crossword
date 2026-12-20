"""
Turn an .xd crossword file into a solution PDF (filled-in grid and clues).

The puzzle is read straight from the file; the database is not touched.
By default the PDF is written next to the input, as <name>-solution.pdf.

Exit status: 0 on success, 1 if the PDF could not be made.

Usage:
    python3 tools/user/xd_to_solution_pdf.py <file.xd> [-o out.pdf]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, ".")
from crossword.adapters.solved_pdf_export_adapter import SolvedPdfExportAdapter
from crossword.adapters.xd_import_adapter import XdImportAdapter
from crossword.ports.export_port import ExportError
from crossword.ports.import_port import PuzzleImportError


def main() -> None:
    """Parse arguments and write the solution PDF."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("xd_file", type=Path, help="Path of the .xd file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Path of the PDF (default: <name>-solution.pdf next to the input)",
    )
    args = parser.parse_args()
    output = args.output or args.xd_file.with_name(f"{args.xd_file.stem}-solution.pdf")

    try:
        xd_to_solution_pdf(args.xd_file, output)
    except (OSError, UnicodeDecodeError, PuzzleImportError, ExportError) as e:
        print(e, file=sys.stderr)
        sys.exit(1)

    print(output)


def xd_to_solution_pdf(xd_path: Path, pdf_path: Path) -> None:
    """Read the .xd file and write its solution PDF to pdf_path."""
    content = xd_path.read_text(encoding="utf-8")
    _title, _author, puzzle = XdImportAdapter().import_puzzle(content)
    pdf_path.write_bytes(SolvedPdfExportAdapter().export_puzzle_to_solved_pdf(puzzle))


if __name__ == "__main__":
    main()

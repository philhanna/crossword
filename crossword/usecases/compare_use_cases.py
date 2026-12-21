# crossword.usecases.compare_use_cases
"""
Compare use cases — show the differences between two puzzles.

Public interface:
  compare_puzzles(user_id, first, second) -> list[str]
  list_versions(user_id, name) -> list[dict]
  unsaved_changes(user_id, saved_name, working_name) -> dict
"""

from crossword import Puzzle
from crossword.ports.import_port import PuzzleImportError
from crossword.ports.persistence_port import PersistencePort, PersistenceError
from crossword.usecases.import_use_cases import ImportUseCases
from crossword.usecases.puzzle_source import PuzzleSource
from crossword.usecases.change_summary import summarize_changes


class PuzzleCompareError(Exception):
    """Raised when two puzzles cannot be compared."""
    pass


class CompareUseCases:
    """
    Compares the title, words and clues of two puzzles of the same shape.

    Constructor injection: takes a PersistencePort and an ImportUseCases
    (used to read puzzle files).
    """

    def __init__(self, persistence: PersistencePort, import_uc: ImportUseCases):
        self.persistence = persistence
        self.import_uc = import_uc

    def compare_puzzles(self, user_id: int, first: PuzzleSource, second: PuzzleSource) -> list[str]:
        """
        Return the changed lines between two puzzles.

        Args:
            user_id: Owner of any database puzzles
            first: Source of the first puzzle
            second: Source of the second puzzle

        Returns:
            Lines starting with '-' (first puzzle only) or '+' (second puzzle
            only), without line endings, no context. Each
            '-' line is immediately followed by its '+' line. Empty if the
            puzzles match.

        Raises:
            PuzzleCompareError: If a puzzle cannot be loaded, or the two puzzles
                differ in size or black squares
        """
        puzzle1 = self._load(user_id, first)
        puzzle2 = self._load(user_id, second)
        self._check_same_shape(puzzle1, puzzle2)

        # Same size and black squares, so every word has a counterpart
        return self._text_changes(puzzle1, puzzle2)

    def list_versions(self, user_id: int, name: str) -> list[dict]:
        """
        List the saved versions of a database puzzle that can be compared.

        Only history rows that kept a content snapshot count. Versions are
        numbered 1 (oldest) upward; `back` is 0 for the newest, -1 for the
        one before it, and so on.

        Returns:
            Dicts with keys: number, back, id, state, comment, changed_at

        Raises:
            PuzzleCompareError: If the puzzle cannot be found
        """
        try:
            history = self.persistence.get_puzzle_state_history(user_id, name)
        except PersistenceError as e:
            raise PuzzleCompareError(f"Cannot load {name}: {e}") from e
        if history is None:
            raise PuzzleCompareError(f"Cannot load {name}: puzzle not found")

        rows = [h for h in history if h["has_content"]]
        return [
            {
                "number": i,
                "back": i - len(rows),
                "id": h["id"],
                "state": h["state"],
                "comment": h["comment"],
                "changed_at": h["changed_at"],
            }
            for i, h in enumerate(rows, start=1)
        ]

    def unsaved_changes(self, user_id: int, saved_name: str, working_name: str) -> dict:
        """
        Describe what saving a working copy would change.

        Unlike compare_puzzles, the two grids may differ. Words are matched
        by direction and starting square, so a word that was only renumbered
        is not reported.

        Args:
            user_id: Owner of both puzzles
            saved_name: The puzzle as last saved
            working_name: The working copy about to be saved over it

        Returns:
            Dict of two lists, both empty if nothing differs:
                summary: one plain-English sentence per kind of change
                changes: lines starting with '-' (saved version only) or '+'
                    (working copy only): grid size, title, black squares,
                    circles, then words

        Raises:
            PuzzleCompareError: If either puzzle cannot be loaded
        """
        old = self._load(user_id, PuzzleSource(PuzzleSource.DB, saved_name))
        new = self._load(user_id, PuzzleSource(PuzzleSource.DB, working_name))

        # Saving drops these clues, so they are not part of the new version
        new.clear_clues_of_incomplete_words()

        diff = []
        if old.n != new.n:
            diff += [f"-Size: {old.n}x{old.n}", f"+Size: {new.n}x{new.n}"]
        diff += self._square_changes("Black square", old.black_cells, new.black_cells)
        diff += self._square_changes("Circle", old.circled_cells, new.circled_cells)
        diff += self._text_changes(old, new, show_locks=True)
        return {"summary": summarize_changes(old, new), "changes": diff}

    @staticmethod
    def _square_changes(label, old_cells, new_cells) -> list[str]:
        """Lines for the squares that lost or gained a black square or circle."""
        old_set = {tuple(cell) for cell in old_cells}
        new_set = {tuple(cell) for cell in new_cells}
        return [
            f"{'-' if cell in old_set else '+'}{label} at row {cell[0]} col {cell[1]}"
            for cell in sorted(old_set ^ new_set)
        ]

    def _load(self, user_id, source: PuzzleSource):
        """Load one puzzle from the database (live or an old version) or a file."""
        try:
            if source.kind == PuzzleSource.FILE:
                return self.import_uc.read_puzzle_from_file(source.value)
            if source.version is not None:
                return self._load_version(user_id, source)
            return self.persistence.load_puzzle(user_id, source.value)
        except (PuzzleImportError, PersistenceError) as e:
            raise PuzzleCompareError(f"Cannot load {source.value}: {e}") from e

    def _load_version(self, user_id, source: PuzzleSource):
        """Load a saved version of a database puzzle from its history."""
        versions = self.list_versions(user_id, source.value)
        if not versions:
            raise PuzzleCompareError(f"{source.value} has no saved versions")

        n = source.version
        index = n - 1 if n >= 1 else len(versions) - 1 + n
        if not 0 <= index < len(versions):
            raise PuzzleCompareError(
                f"{source.value} has no version {n} "
                f"(it has {len(versions)}, numbered 1 to {len(versions)}, "
                f"or 0 to {1 - len(versions)} counting back)"
            )

        content = self.persistence.get_puzzle_state_history_content(
            user_id, source.value, versions[index]["id"]
        )
        if content is None:
            raise PuzzleCompareError(f"{source.value}@{n} has no saved content")
        return Puzzle.from_json(content)

    @staticmethod
    def _check_same_shape(puzzle1, puzzle2) -> None:
        """Raise PuzzleCompareError unless sizes and black squares match."""
        if puzzle1.n != puzzle2.n:
            raise PuzzleCompareError(
                f"Puzzle sizes differ: {puzzle1.n}x{puzzle1.n} and {puzzle2.n}x{puzzle2.n}"
            )
        black1 = set(puzzle1.black_cells)
        black2 = set(puzzle2.black_cells)
        if black1 != black2:
            where = sorted(black1 ^ black2)
            shown = ", ".join(f"row {r} col {c}" for r, c in where[:5])
            if len(where) > 5:
                shown += ", ..."
            raise PuzzleCompareError(f"Black squares differ at {shown}")

    @staticmethod
    def _text_changes(old, new, show_locks=False) -> list[str]:
        """
        Changed lines for the title, then Across words, then Down words.

        show_locks: also report, and mark, locked words
        """
        diff = []
        old_title = (old.title or "").strip()
        new_title = (new.title or "").strip()
        if old_title != new_title:
            diff += [f"-Title: {old_title}", f"+Title: {new_title}"]
        diff += CompareUseCases._word_changes(
            old.across_words, new.across_words, "A", show_locks)
        diff += CompareUseCases._word_changes(
            old.down_words, new.down_words, "D", show_locks)
        return diff

    @staticmethod
    def _word_changes(old_words, new_words, direction, show_locks) -> list[str]:
        """
        Changed lines for the words of one direction, matched by starting
        square. Each '-' line is immediately followed by its '+' line.
        """

        def by_start(words):
            result = {}
            for seq, word in words.items():
                text = word.get_text()
                clue = (word.get_clue() or "").strip()
                locked = show_locks and word.is_locked()
                line = CompareUseCases._word_line(seq, direction, word)
                if locked:
                    line += "  [locked]"
                blank = not text.strip() and not clue and not locked
                start = tuple(next(iter(word.cell_iterator())))
                result[start] = ((text, clue, locked), blank, line)
            return result

        old_by_start = by_start(old_words)
        new_by_start = by_start(new_words)
        missing = (None, True, None)

        diff = []
        for start in sorted(old_by_start.keys() | new_by_start.keys()):
            old_content, old_blank, old_line = old_by_start.get(start, missing)
            new_content, new_blank, new_line = new_by_start.get(start, missing)

            # Empty slots that come and go with grid edits are only noise
            if old_content == new_content or (old_blank and new_blank):
                continue
            if old_line:
                diff.append(f"-{old_line}")
            if new_line:
                diff.append(f"+{new_line}")
        return diff

    @staticmethod
    def _word_line(seq, direction, word) -> str:
        """'<number><A or D> <ANSWER>  <clue>', blank squares shown as '.'."""
        text = word.get_text().replace(" ", ".")
        clue = (word.get_clue() or "").strip()
        return f"{seq}{direction} {text}  {clue}".rstrip()

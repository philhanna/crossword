"""
SQLitePersistenceAdapter - SQLite implementation of the Persistence Port.

Uses sqlite3 directly (no ORM). The persisted construction unit is a puzzle.
"""

import functools
import sqlite3
import threading
from datetime import datetime
from crossword import Puzzle
from crossword.ports.persistence_port import (
    PersistencePort, PersistenceError, PuzzleNotFoundError, PuzzleExistsError,
    AttachmentNotFoundError, AttachmentExistsError,
)
from crossword.domain.attachment import Attachment
from crossword.domain.attachment_version import AttachmentVersion

# The latest puzzle_state_history row per puzzle_id, used wherever "current
# state" needs to be derived rather than read from a column.
LATEST_STATE_SQL = """
    SELECT puzzle_id, state, publisher, date_submitted, date_published
    FROM puzzle_state_history
    WHERE id IN (SELECT MAX(id) FROM puzzle_state_history GROUP BY puzzle_id)
"""

# The latest 'submitted' puzzle_state_history row per puzzle_id, so a puzzle
# that has since moved on (e.g. to 'archived') still knows who it went to.
LATEST_SUBMITTED_SQL = """
    SELECT puzzle_id, publisher
    FROM puzzle_state_history
    WHERE id IN (SELECT MAX(id) FROM puzzle_state_history
                 WHERE state = 'submitted' GROUP BY puzzle_id)
"""


def _synchronized(method):
    """
    Serialize access to the shared SQLite connection.

    The HTTP server handles requests on multiple threads, so without this two
    requests could interleave statements on the one connection and commit each
    other's half-finished work.
    """

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)

    return wrapper


class SQLitePersistenceAdapter(PersistencePort):
    """
    SQLite adapter for persistent storage of unified puzzles.

    Connects to a SQLite database and implements CRUD operations.
    All operations are synchronous. The connection is shared between threads
    and every public method is serialized by a lock.
    """

    def __init__(self, db_path: str):
        """
        Initialize the adapter with a database path.

        Args:
            db_path: Path to SQLite database file (or ":memory:" for in-memory DB)

        Raises:
            PersistenceError: If database connection fails
        """
        self.db_path = db_path
        self._lock = threading.RLock()
        try:
            self.conn = sqlite3.connect(db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Enable column access by name
            self.conn.execute("PRAGMA foreign_keys = ON")
            self._ensure_schema_compatibility()
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to connect to database {db_path}: {e}")

    def _table_exists(self, table_name: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table_name,),
        )
        return cursor.fetchone() is not None

    def _column_exists(self, table_name: str, column_name: str) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        rows = cursor.fetchall()
        return any(row["name"] == column_name for row in rows)

    def _reject_unmigrated_schema(self) -> None:
        """
        Refuse to open a database that predates a schema migration.

        The CREATE TABLE IF NOT EXISTS statements below would otherwise run
        happily against an old database, leaving it half-upgraded: an empty
        puzzle_state_history beside the old state columns, so every puzzle
        silently loses its state. Raise instead, naming the tool that brings
        the database forward. A brand-new database has no tables and passes.
        """
        if self._table_exists("puzzles") and self._column_exists("puzzles", "state"):
            self._raise_unmigrated("tools/dev/migrate_puzzle_state_history.py")
        if self._table_exists("puzzle_state_history"):
            if not self._column_exists("puzzle_state_history", "content"):
                self._raise_unmigrated("tools/dev/migrate_puzzle_content_snapshots.py")
            if not self._column_exists("puzzle_state_history", "comment"):
                self._raise_unmigrated("tools/dev/migrate_puzzle_save_comments.py")

    def _raise_unmigrated(self, tool: str) -> None:
        raise PersistenceError(
            f"Database {self.db_path} uses an older schema. Run {tool} on it"
            " (then any later migrate_puzzle_*.py tools, in commit order) and"
            " point 'dbfile' at the new file."
        )

    def _ensure_schema_compatibility(self) -> None:
        """
        Bring the SQLite schema forward to the puzzle-centric layout expected
        by the merged editor work.
        """
        try:
            self._reject_unmigrated_schema()
            cursor = self.conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS puzzles (
                    id          INTEGER PRIMARY KEY,
                    userid      INTEGER NOT NULL,
                    puzzlename  TEXT NOT NULL,
                    created     TEXT NOT NULL,
                    modified    TEXT NOT NULL,
                    last_mode   TEXT NOT NULL DEFAULT 'puzzle'
                                    CHECK (last_mode IN ('grid', 'puzzle')),
                    jsonstr     TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_puzzles_userid_puzzlename
                ON puzzles(userid, puzzlename)
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS puzzle_state_history (
                    id              INTEGER PRIMARY KEY,
                    puzzle_id       INTEGER NOT NULL REFERENCES puzzles(id) ON DELETE CASCADE,
                    state           TEXT NOT NULL CHECK (state IN (
                                        'draft','filled','finished',
                                        'submitted','published','archived')),
                    publisher       TEXT,
                    date_submitted  TEXT,
                    date_published  TEXT,
                    content         TEXT,
                    comment         TEXT,
                    changed_at      TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_puzzle_state_history_puzzle
                ON puzzle_state_history(puzzle_id, id DESC)
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS puzzle_attachments (
                    id          INTEGER PRIMARY KEY,
                    puzzle_id   INTEGER NOT NULL REFERENCES puzzles(id) ON DELETE CASCADE,
                    name        TEXT NOT NULL,
                    path        TEXT NOT NULL,
                    UNIQUE (puzzle_id, name)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS puzzle_attachment_versions (
                    id              INTEGER PRIMARY KEY,
                    attachment_id   INTEGER NOT NULL
                                        REFERENCES puzzle_attachments(id) ON DELETE CASCADE,
                    content         BLOB NOT NULL,
                    sha256          TEXT NOT NULL,
                    size            INTEGER NOT NULL,
                    stored_at       TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_attachment_versions
                ON puzzle_attachment_versions(attachment_id, id DESC)
            """)

            self.conn.commit()
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to ensure schema compatibility: {e}")

    @_synchronized
    def init_schema(self) -> None:
        """
        Initialize the database schema (for testing with :memory: databases).

        On production databases, the schema should already exist.

        Raises:
            PersistenceError: If schema creation fails
        """
        try:
            self._ensure_schema_compatibility()
        except PersistenceError:
            raise
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to initialize schema: {e}")

    # ======================================================================
    # Puzzle Operations
    # ======================================================================

    @_synchronized
    def save_puzzle(self, user_id: int, name: str, puzzle: Puzzle) -> None:
        """Save a puzzle to the database."""
        try:
            jsonstr = puzzle.to_json()
            now = datetime.now().isoformat()
            last_mode = getattr(puzzle, "last_mode", "puzzle")
            cursor = self.conn.cursor()

            # Check if puzzle already exists
            cursor.execute(
                "SELECT id FROM puzzles WHERE userid = ? AND puzzlename = ?",
                (user_id, name),
            )
            existing = cursor.fetchone()

            if existing:
                # Update existing puzzle
                cursor.execute(
                    """UPDATE puzzles
                       SET jsonstr = ?, modified = ?, last_mode = ?
                       WHERE userid = ? AND puzzlename = ?""",
                    (jsonstr, now, last_mode, user_id, name),
                )
            else:
                # Insert new puzzle
                cursor.execute(
                    """INSERT INTO puzzles (userid, puzzlename, created, modified, last_mode, jsonstr)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (user_id, name, now, now, last_mode, jsonstr),
                )

            self.conn.commit()
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to save puzzle: {e}")

    @_synchronized
    def load_puzzle(self, user_id: int, name: str) -> Puzzle:
        """Load a puzzle from the database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT jsonstr, last_mode FROM puzzles WHERE userid = ? AND puzzlename = ?",
                (user_id, name),
            )
            row = cursor.fetchone()

            if not row:
                raise PuzzleNotFoundError(f"Puzzle '{name}' not found for user {user_id}")

            puzzle = Puzzle.from_json(row["jsonstr"])
            row_last_mode = row["last_mode"] if "last_mode" in row.keys() else None
            if row_last_mode:
                puzzle.last_mode = row_last_mode
            return puzzle
        except PersistenceError:
            raise
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to load puzzle: {e}")
        except Exception as e:
            raise PersistenceError(f"Failed to deserialize puzzle: {e}")

    @_synchronized
    def delete_puzzle(self, user_id: int, name: str) -> None:
        """Delete a puzzle from the database."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "DELETE FROM puzzles WHERE userid = ? AND puzzlename = ?",
                (user_id, name),
            )

            if cursor.rowcount == 0:
                raise PuzzleNotFoundError(f"Puzzle '{name}' not found for user {user_id}")

            self.conn.commit()
        except PersistenceError:
            raise
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to delete puzzle: {e}")

    @_synchronized
    def set_puzzle_state(self, user_id: int, name: str, state: str, *,
                         publisher: str | None = None,
                         date_submitted: str | None = None,
                         date_published: str | None = None,
                         comment: str | None = None) -> None:
        """Append a new state-history row, snapshotting the puzzle's current content."""
        try:
            now = datetime.now().isoformat()
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO puzzle_state_history
                        (puzzle_id, state, publisher, date_submitted, date_published,
                         content, comment, changed_at)
                    SELECT id, ?, ?, ?, ?, jsonstr, ?, ? FROM puzzles WHERE userid = ? AND puzzlename = ?""",
                (state, publisher, date_submitted, date_published, comment, now, user_id, name),
            )

            if cursor.rowcount == 0:
                raise PuzzleNotFoundError(f"Puzzle '{name}' not found for user {user_id}")

            cursor.execute(
                "UPDATE puzzles SET modified = ? WHERE userid = ? AND puzzlename = ?",
                (now, user_id, name),
            )

            self.conn.commit()
        except PersistenceError:
            raise
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to set puzzle state: {e}")

    @_synchronized
    def get_puzzle_state(self, user_id: int, name: str) -> dict | None:
        """Return the most recent state-history row for this puzzle, or None if absent."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """SELECT h.state, h.publisher, h.date_submitted, h.date_published
                   FROM puzzles p
                   JOIN puzzle_state_history h ON h.puzzle_id = p.id
                   WHERE p.userid = ? AND p.puzzlename = ?
                   ORDER BY h.id DESC LIMIT 1""",
                (user_id, name),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return {
                "state": row["state"],
                "publisher": row["publisher"],
                "date_submitted": row["date_submitted"],
                "date_published": row["date_published"],
            }
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to get puzzle state: {e}")

    @_synchronized
    def get_puzzle_state_history(self, user_id: int, name: str) -> list[dict] | None:
        """Return every state-history row for this puzzle, oldest first, or None if absent."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT id FROM puzzles WHERE userid = ? AND puzzlename = ?",
                (user_id, name),
            )
            if cursor.fetchone() is None:
                return None

            cursor.execute(
                """SELECT h.id, h.state, h.publisher, h.date_submitted, h.date_published,
                          h.content IS NOT NULL AS has_content, h.comment, h.changed_at
                   FROM puzzles p
                   JOIN puzzle_state_history h ON h.puzzle_id = p.id
                   WHERE p.userid = ? AND p.puzzlename = ?
                   ORDER BY h.id ASC""",
                (user_id, name),
            )
            return [
                {
                    "id": row["id"],
                    "state": row["state"],
                    "publisher": row["publisher"],
                    "date_submitted": row["date_submitted"],
                    "date_published": row["date_published"],
                    "has_content": bool(row["has_content"]),
                    "comment": row["comment"],
                    "changed_at": row["changed_at"],
                }
                for row in cursor.fetchall()
            ]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to get puzzle state history: {e}")

    @_synchronized
    def get_puzzle_state_history_content(self, user_id: int, name: str, history_id: int) -> str | None:
        """Return the saved puzzle-content JSON for one history row, or None if
        that row doesn't exist, doesn't belong to this puzzle/user, or predates
        this feature (no content saved)."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """SELECT h.content
                   FROM puzzles p
                   JOIN puzzle_state_history h ON h.puzzle_id = p.id
                   WHERE p.userid = ? AND p.puzzlename = ? AND h.id = ?""",
                (user_id, name, history_id),
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return row["content"]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to get puzzle state history content: {e}")

    @_synchronized
    def rename_puzzle(self, user_id: int, old_name: str, new_name: str) -> None:
        """Rename in place, preserving id — state history (keyed by puzzle_id) follows."""
        try:
            now = datetime.now().isoformat()
            cursor = self.conn.cursor()
            cursor.execute(
                """UPDATE puzzles SET puzzlename = ?, modified = ?
                   WHERE userid = ? AND puzzlename = ?""",
                (new_name, now, user_id, old_name),
            )

            if cursor.rowcount == 0:
                raise PuzzleNotFoundError(f"Puzzle '{old_name}' not found for user {user_id}")

            self.conn.commit()
        except PersistenceError:
            raise
        except sqlite3.IntegrityError:
            raise PuzzleExistsError(f"Puzzle '{new_name}' already exists for user {user_id}")
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to rename puzzle: {e}")

    @_synchronized
    def list_puzzles(self, user_id: int, state: str | None = None) -> list[str]:
        """Get list of puzzle names for a user, sorted by most recently modified."""
        try:
            cursor = self.conn.cursor()
            if state is None:
                cursor.execute(
                    """SELECT puzzlename FROM puzzles
                       WHERE userid = ?
                       ORDER BY modified DESC""",
                    (user_id,),
                )
            else:
                cursor.execute(
                    f"""SELECT p.puzzlename FROM puzzles p
                        JOIN ({LATEST_STATE_SQL}) h ON h.puzzle_id = p.id
                        WHERE p.userid = ? AND h.state = ?
                        ORDER BY p.modified DESC""",
                    (user_id, state),
                )
            rows = cursor.fetchall()
            return [row["puzzlename"] for row in rows if row["puzzlename"] is not None]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to list puzzles: {e}")

    @_synchronized
    def list_puzzle_summaries(self, user_id: int) -> list[dict]:
        """Return summary rows for the user's real puzzles, most recent first."""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                f"""SELECT p.puzzlename, p.modified, h.state, h.publisher,
                           h.date_submitted, h.date_published,
                           s.publisher AS submitted_publisher
                    FROM puzzles p
                    LEFT JOIN ({LATEST_STATE_SQL}) h ON h.puzzle_id = p.id
                    LEFT JOIN ({LATEST_SUBMITTED_SQL}) s ON s.puzzle_id = p.id
                    WHERE p.userid = ?
                      AND p.puzzlename IS NOT NULL
                      AND p.puzzlename NOT LIKE '@_@_wc@_@_%' ESCAPE '@'
                      AND p.puzzlename NOT LIKE '@_@_new@_@_%' ESCAPE '@'
                    ORDER BY p.modified DESC""",
                (user_id,),
            )
            rows = cursor.fetchall()
            return [
                {
                    "name": row["puzzlename"],
                    "modified": row["modified"],
                    "state": row["state"],
                    "publisher": row["publisher"],
                    "date_submitted": row["date_submitted"],
                    "date_published": row["date_published"],
                    "submitted_publisher": row["submitted_publisher"],
                }
                for row in rows
            ]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to list puzzle summaries: {e}")

    # ======================================================================
    # Attachment Operations
    # ======================================================================

    @_synchronized
    def list_attachments(self, user_id: int, puzzle_name: str) -> list[Attachment]:
        try:
            puzzle_id = self._puzzle_id(user_id, puzzle_name)
            rows = self.conn.execute(
                "SELECT id, name, path FROM puzzle_attachments"
                " WHERE puzzle_id = ? ORDER BY name",
                (puzzle_id,),
            ).fetchall()
            return [Attachment(row["id"], row["name"], row["path"]) for row in rows]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to list attachments: {e}")

    @_synchronized
    def get_attachment(self, user_id: int, puzzle_name: str, attachment_id: int) -> Attachment:
        try:
            row = self.conn.execute(
                """SELECT a.id, a.name, a.path
                   FROM puzzles p
                   JOIN puzzle_attachments a ON a.puzzle_id = p.id
                   WHERE p.userid = ? AND p.puzzlename = ? AND a.id = ?""",
                (user_id, puzzle_name, attachment_id),
            ).fetchone()
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to get attachment: {e}")
        if row is None:
            raise AttachmentNotFoundError(f"Attachment not found in puzzle '{puzzle_name}'")
        return Attachment(row["id"], row["name"], row["path"])

    @_synchronized
    def add_attachment(self, user_id: int, puzzle_name: str, name: str, path: str,
                       content: bytes, sha256: str, size: int) -> Attachment:
        try:
            puzzle_id = self._puzzle_id(user_id, puzzle_name)

            # One transaction: an attachment never exists without a version
            with self.conn:
                attachment_id = self.conn.execute(
                    "INSERT INTO puzzle_attachments (puzzle_id, name, path) VALUES (?, ?, ?)",
                    (puzzle_id, name, path),
                ).lastrowid
                self._insert_version(attachment_id, content, sha256, size)
            return Attachment(attachment_id, name, path)
        except sqlite3.IntegrityError:
            raise AttachmentExistsError(f"This puzzle already has an attachment named '{name}'")
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to add attachment: {e}")

    @_synchronized
    def update_attachment(self, user_id: int, puzzle_name: str, attachment_id: int,
                          name: str, path: str) -> None:
        self.get_attachment(user_id, puzzle_name, attachment_id)
        try:
            with self.conn:
                self.conn.execute(
                    "UPDATE puzzle_attachments SET name = ?, path = ? WHERE id = ?",
                    (name, path, attachment_id),
                )
        except sqlite3.IntegrityError:
            raise AttachmentExistsError(f"This puzzle already has an attachment named '{name}'")
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to update attachment: {e}")

    @_synchronized
    def delete_attachment(self, user_id: int, puzzle_name: str, attachment_id: int) -> None:
        self.get_attachment(user_id, puzzle_name, attachment_id)
        try:
            with self.conn:
                self.conn.execute(
                    "DELETE FROM puzzle_attachments WHERE id = ?", (attachment_id,))
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to delete attachment: {e}")

    @_synchronized
    def add_version_if_changed(self, attachment_id: int, content: bytes,
                               sha256: str, size: int) -> bool:
        try:
            row = self.conn.execute(
                "SELECT sha256 FROM puzzle_attachment_versions"
                " WHERE attachment_id = ? ORDER BY id DESC LIMIT 1",
                (attachment_id,),
            ).fetchone()
            if row is not None and row["sha256"] == sha256:
                return False
            with self.conn:
                self._insert_version(attachment_id, content, sha256, size)
            return True
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to store attachment version: {e}")

    @_synchronized
    def list_attachment_versions(self, attachment_id: int) -> list[AttachmentVersion]:
        try:
            rows = self.conn.execute(
                "SELECT id, sha256, size, stored_at FROM puzzle_attachment_versions"
                " WHERE attachment_id = ? ORDER BY id DESC",
                (attachment_id,),
            ).fetchall()
            return [
                AttachmentVersion(row["id"], row["sha256"], row["size"], row["stored_at"])
                for row in rows
            ]
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to list attachment versions: {e}")

    @_synchronized
    def get_attachment_content(self, attachment_id: int, version_id: int) -> bytes:
        try:
            row = self.conn.execute(
                "SELECT content FROM puzzle_attachment_versions"
                " WHERE attachment_id = ? AND id = ?",
                (attachment_id, version_id),
            ).fetchone()
        except sqlite3.Error as e:
            raise PersistenceError(f"Failed to read attachment version: {e}")
        if row is None:
            raise AttachmentNotFoundError(f"Version {version_id} not found")
        return row["content"]

    def _puzzle_id(self, user_id: int, name: str) -> int:
        row = self.conn.execute(
            "SELECT id FROM puzzles WHERE userid = ? AND puzzlename = ?",
            (user_id, name),
        ).fetchone()
        if row is None:
            raise PuzzleNotFoundError(f"Puzzle '{name}' not found for user {user_id}")
        return row["id"]

    def _insert_version(self, attachment_id: int, content: bytes,
                        sha256: str, size: int) -> None:
        self.conn.execute(
            """INSERT INTO puzzle_attachment_versions
                    (attachment_id, content, sha256, size, stored_at)
               VALUES (?, ?, ?, ?, ?)""",
            (attachment_id, content, sha256, size, datetime.now().isoformat()),
        )

    @_synchronized
    def close(self) -> None:
        """Close the database connection."""
        if hasattr(self, "conn") and self.conn:
            self.conn.close()

    def __del__(self):
        """Ensure connection is closed on deletion."""
        self.close()

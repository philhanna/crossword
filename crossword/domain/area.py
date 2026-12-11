from dataclasses import dataclass


@dataclass(frozen=True)
class Area:
    """A rectangle of grid squares. Rows and columns count from 1, and the
    edges are part of the rectangle."""

    top: int
    left: int
    bottom: int
    right: int

    def contains(self, r: int, c: int) -> bool:
        return self.top <= r <= self.bottom and self.left <= c <= self.right

    def fits(self, size: int) -> bool:
        """True if the rectangle is the right way round and inside a grid of
        this size."""
        return 1 <= self.top <= self.bottom <= size and 1 <= self.left <= self.right <= size

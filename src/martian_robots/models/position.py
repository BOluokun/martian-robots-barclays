from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    """A grid coordinate. Two positions with the same x and y are equal and hash the same."""

    x: int
    y: int

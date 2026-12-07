"""The values read from the input, before any planet or robot is built.

Kept separate from the parser (which depends on the models) so the models can use
these types without importing the parser.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RobotSpec:
    """A robot's starting state and instructions, as read from the input."""

    x: int
    y: int
    orientation: str
    instructions: str


@dataclass
class ParsedInput:
    """Everything read from the input: the grid size and the robots in order."""

    top_right: tuple[int, int]
    robots: list[RobotSpec]

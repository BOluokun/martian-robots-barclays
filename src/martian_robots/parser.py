"""Turn the raw input text into the values needed to build the planet and its robots.

Input format:
    line 1:        max_x max_y        (upper-right corner; lower-left is 0 0)
    then per robot two lines:
                   x y orientation    (e.g. "1 1 E")
                   instructions       (e.g. "RFRFRFRF", may be empty)

Format errors (bad numbers, unknown orientations or commands, missing lines) are
caught here, before any robot moves. Whether a robot starts on the grid is the
Planet's decision, not the parser's.
"""

import re
from dataclasses import dataclass

MAX_COORDINATE = 50
MAX_INSTRUCTION_LENGTH = 99  # The brief says "less than 100 characters".

# Placeholders until the Orientation enum and the command lookup table exist.
VALID_ORIENTATIONS = ("N", "E", "S", "W")
VALID_COMMANDS = ("L", "R", "F")

_INTEGER = re.compile(r"-?[0-9]+")


class ParseError(ValueError):
    """The input text does not follow the expected format."""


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


class Parser:
    """Parses the full input text into a ParsedInput, or raises ParseError."""

    def parse(self, text: str) -> ParsedInput:
        lines = text.splitlines()
        if not lines:
            raise ParseError("input is empty: expected the grid size on line 1")

        top_right = self._parse_grid(lines[0], line_number=1)

        robots = []
        for position_index in range(1, len(lines), 2):
            position_line_number = position_index + 1
            instruction_index = position_index + 1
            instruction_line_number = instruction_index + 1

            if instruction_index >= len(lines):
                raise _error(
                    position_line_number,
                    "robot position has no instruction line after it",
                )
            x, y, orientation = self._parse_position(
                lines[position_index], position_line_number
            )
            instructions = self._parse_instructions(
                lines[instruction_index], instruction_line_number
            )
            robots.append(RobotSpec(x, y, orientation, instructions))

        return ParsedInput(top_right=top_right, robots=robots)

    def _parse_grid(self, line: str, line_number: int) -> tuple[int, int]:
        tokens = line.split()
        if len(tokens) != 2:
            raise _error(
                line_number,
                f"expected the grid size as two integers 'max_x max_y', got {line!r}",
            )
        max_x, max_y = (_parse_int(token, line_number) for token in tokens)
        for value in (max_x, max_y):
            if not 0 <= value <= MAX_COORDINATE:
                raise _error(
                    line_number,
                    f"grid coordinate {value} must be between 0 and {MAX_COORDINATE}",
                )
        return max_x, max_y

    def _parse_position(self, line: str, line_number: int) -> tuple[int, int, str]:
        tokens = line.split()
        if len(tokens) != 3:
            raise _error(
                line_number,
                f"expected a robot position 'x y orientation', got {line!r}",
            )
        x = _parse_int(tokens[0], line_number)
        y = _parse_int(tokens[1], line_number)

        orientation = tokens[2].upper()
        if orientation not in VALID_ORIENTATIONS:
            raise _error(
                line_number,
                f"unknown orientation {tokens[2]!r}, "
                f"expected one of {', '.join(VALID_ORIENTATIONS)}",
            )
        return x, y, orientation

    def _parse_instructions(self, line: str, line_number: int) -> str:
        if len(line) > MAX_INSTRUCTION_LENGTH:
            raise _error(
                line_number,
                f"instructions are {len(line)} characters long, "
                f"the maximum is {MAX_INSTRUCTION_LENGTH}",
            )
        instructions = line.upper()
        for column, command in enumerate(instructions, start=1):
            if command not in VALID_COMMANDS:
                raise _error(
                    line_number,
                    f"unknown command {line[column - 1]!r} at position {column}, "
                    f"expected one of {', '.join(VALID_COMMANDS)}",
                )
        return instructions


def _parse_int(token: str, line_number: int) -> int:
    if not _INTEGER.fullmatch(token):
        raise _error(line_number, f"expected an integer, got {token!r}")
    return int(token)


def _error(line_number: int, message: str) -> ParseError:
    return ParseError(f"line {line_number}: {message}")

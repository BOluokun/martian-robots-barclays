from abc import ABC, abstractmethod

from martian_robots.models.orientation import Orientation
from martian_robots.models.position import Position


class Command(ABC):
    """An instruction a robot can carry out.

    A command only proposes where the robot would end up. Whether the robot may
    actually move there (staying on the grid, scents) is decided by the Planet.
    """

    @abstractmethod
    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        """Return the position and orientation the robot would have after this command."""

    @staticmethod
    def command_for(letter: str) -> "Command":
        """Return the command for an instruction letter, e.g. "F" gives Forward."""
        try:
            command_class = _COMMANDS_BY_LETTER[letter]
        except KeyError:
            raise ValueError(f"unknown command {letter!r}") from None
        return command_class()

    @staticmethod
    def letters() -> tuple[str, ...]:
        """Every instruction letter that has a command, e.g. ("L", "R", "F")."""
        return tuple(_COMMANDS_BY_LETTER)


class Left(Command):
    """Turn 90 degrees left, staying on the same grid point."""

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        return position, orientation.left()


class Right(Command):
    """Turn 90 degrees right, staying on the same grid point."""

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        return position, orientation.right()


class Forward(Command):
    """Move one grid point in the direction the robot is facing.

    The new position may be off the grid; the Planet decides what happens then.
    """

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        dx, dy = orientation.step
        return Position(position.x + dx, position.y + dy), orientation


# The instruction letter for each command, looked up through Command.command_for.
# A new command type needs a class above and one entry here.
_COMMANDS_BY_LETTER: dict[str, type[Command]] = {
    "L": Left,
    "R": Right,
    "F": Forward,
}

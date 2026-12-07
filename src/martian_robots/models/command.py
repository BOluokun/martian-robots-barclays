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


# Placeholders: each command leaves the robot where it is until movement is implemented.


class Left(Command):
    """Turn 90 degrees left, staying on the same grid point."""

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        return position, orientation


class Right(Command):
    """Turn 90 degrees right, staying on the same grid point."""

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        return position, orientation


class Forward(Command):
    """Move one grid point in the direction the robot is facing."""

    def execute(
        self, position: Position, orientation: Orientation
    ) -> tuple[Position, Orientation]:
        return position, orientation

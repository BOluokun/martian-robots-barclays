from martian_robots.models.command import Command
from martian_robots.models.orientation import Orientation
from martian_robots.models.position import Position


class Robot:
    """A robot on Mars: where it is, which way it faces, and the commands it will run."""

    def __init__(
        self, position: Position, orientation: Orientation, instructions: list[Command]
    ) -> None:
        self.position = position
        self.orientation = orientation
        self.instructions = instructions
        self.lost = False

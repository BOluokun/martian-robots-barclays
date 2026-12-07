from dataclasses import dataclass

from martian_robots.models.command import Command
from martian_robots.models.errors import InvalidSetupError
from martian_robots.models.orientation import Orientation
from martian_robots.models.position import Position
from martian_robots.parsed_input import RobotSpec

MAX_INSTRUCTIONS = 99  # The brief says instruction strings are less than 100 characters.


@dataclass(frozen=True)
class RobotResult:
    """Where a robot finished, and whether it fell off the grid."""

    x: int
    y: int
    orientation: str
    lost: bool


class Robot:
    """A robot on Mars: where it is, which way it faces, and the commands it will run."""

    def __init__(
        self, position: Position, orientation: Orientation, instructions: list[Command]
    ) -> None:
        if len(instructions) > MAX_INSTRUCTIONS:
            raise InvalidSetupError(
                f"has {len(instructions)} instructions, the maximum is {MAX_INSTRUCTIONS}"
            )
        self.position = position
        self.orientation = orientation
        self.instructions = instructions
        self.lost = False
        self._next_instruction_index = 0

    def next_command(self) -> Command | None:
        """Return the next command to run and move past it, or None if there is nothing left.

        A lost robot has nothing left to run, even if it had instructions remaining.
        """
        if self.lost or self._next_instruction_index >= len(self.instructions):
            return None
        command = self.instructions[self._next_instruction_index]
        self._next_instruction_index += 1
        return command

    @staticmethod
    def create(spec: RobotSpec) -> "Robot":
        """Build a robot from its parsed input, turning each instruction letter into a command."""
        return Robot(
            position=Position(spec.x, spec.y),
            orientation=Orientation(spec.orientation),
            instructions=[Command.command_for(letter) for letter in spec.instructions],
        )

    @staticmethod
    def result_for(robot: "Robot") -> RobotResult:
        """Report where the robot is now, which way it faces, and whether it is lost."""
        return RobotResult(
            x=robot.position.x,
            y=robot.position.y,
            orientation=robot.orientation.value,
            lost=robot.lost,
        )

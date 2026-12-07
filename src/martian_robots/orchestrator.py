"""Runs every robot from the parsed input, in order, and collects where each one ends up."""

from dataclasses import dataclass

from martian_robots.models import (
    InvalidSetupError,
    MoveOutcome,
    Planet,
    Position,
    Robot,
    RobotResult,
)
from martian_robots.parser import RobotSpec
from martian_robots.parser import ParsedInput


@dataclass
class MartianRobotsOutput:
    """The result of every robot, in the order they appeared in the input."""

    robots: list[RobotResult]


class MartianRobots:
    """Orchestrates a run: builds the planet and robots, then runs each robot in turn."""

    def __init__(self, parsed_input: ParsedInput) -> None:
        self._parsed_input = parsed_input
        self.planet: Planet | None = None
        self.robots: list[Robot] = []

    def setup(self) -> None:
        """Create the planet and every robot, with its commands, from the parsed input.

        Raises InvalidSetupError, naming the robot by its position in the input,
        if a robot is invalid or starts off the grid. This happens before any
        robot moves.
        """
        max_x, max_y = self._parsed_input.top_right
        self.planet = Planet(top_right=Position(max_x, max_y))
        self.robots = [
            self._create_robot_on_planet(robot_number, spec)
            for robot_number, spec in enumerate(self._parsed_input.robots, start=1)
        ]

    def _create_robot_on_planet(self, robot_number: int, spec: RobotSpec) -> Robot:
        try:
            robot = Robot.create(spec)
        except InvalidSetupError as error:
            raise InvalidSetupError(f"robot {robot_number}: {error}") from None
        if not self.planet.is_on_grid(robot.position):
            raise InvalidSetupError(
                f"robot {robot_number}: starts at ({spec.x}, {spec.y}), outside the grid "
                f"(0, 0) to ({self.planet.top_right.x}, {self.planet.top_right.y})"
            )
        return robot

    def try_next_instruction(self, robot: Robot) -> MoveOutcome | None:
        """Run the robot's next command, if the planet allows it.

        The command proposes a new position and orientation; the planet decides
        the outcome, which is applied to the robot and returned. Returns None if
        the robot has no instructions left (or is already lost).
        """
        if self.planet is None:
            raise RuntimeError("call setup() before running instructions")

        command = robot.next_command()
        if command is None:
            return None

        proposed_position, proposed_orientation = command.execute(robot.position, robot.orientation)
        outcome = self.planet.resolve_move(robot.position, proposed_position)

        if outcome is MoveOutcome.ALLOWED:
            robot.position = proposed_position
            robot.orientation = proposed_orientation
        elif outcome is MoveOutcome.LOST:
            robot.lost = True
        # IGNORED: the robot stays where it is, facing the same way.
        return outcome

    def run(self) -> MartianRobotsOutput:
        """Set up the planet and robots, run each robot's instructions in turn, and
        report where each one ended up.

        Robots run one after another, so scents left by earlier robots protect later ones.
        """
        self.setup()
        for robot in self.robots:
            while self.try_next_instruction(robot) is not None:
                pass
        return MartianRobotsOutput(robots=[Robot.result_for(robot) for robot in self.robots])

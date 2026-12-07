"""Runs every robot from the parsed input, in order, and collects where each one ends up."""

from dataclasses import dataclass

from martian_robots.models import Planet, Position, Robot, RobotResult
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
        """Create the planet and every robot, with its commands, from the parsed input."""
        max_x, max_y = self._parsed_input.top_right
        self.planet = Planet(top_right=Position(max_x, max_y))
        self.robots = [Robot.create(spec) for spec in self._parsed_input.robots]

    def run(self) -> MartianRobotsOutput:
        """Set up the planet and robots, then report where each robot ended up."""
        self.setup()
        # Robots don't carry out their commands yet, so each one is still at its
        # starting position.
        return MartianRobotsOutput(robots=[Robot.result_for(robot) for robot in self.robots])

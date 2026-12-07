"""Runs every robot from the parsed input, in order, and collects where each one ends up."""

from dataclasses import dataclass

from martian_robots.parser import ParsedInput


@dataclass(frozen=True)
class RobotResult:
    """Where a robot finished, and whether it fell off the grid."""

    x: int
    y: int
    orientation: str
    lost: bool


@dataclass
class MartianRobotsOutput:
    """The result of every robot, in the order they appeared in the input."""

    robots: list[RobotResult]


class MartianRobots:
    """Orchestrates a run: builds the planet and robots, then runs each robot in turn."""

    def __init__(self, parsed_input: ParsedInput) -> None:
        self._parsed_input = parsed_input

    def run(self) -> MartianRobotsOutput:
        # Placeholder until Planet, Robot and the commands exist: robots don't
        # move yet, so each one is reported at its starting position.
        results = [
            RobotResult(x=spec.x, y=spec.y, orientation=spec.orientation, lost=False)
            for spec in self._parsed_input.robots
        ]
        return MartianRobotsOutput(robots=results)

from enum import Enum

from martian_robots.models.position import Position


class MoveOutcome(Enum):
    """What happens when a robot tries to go to a proposed position."""

    ALLOWED = "allowed"  # The robot takes the proposed position (or turns on the spot).
    IGNORED = "ignored"  # Off the grid from a scented point: the robot stays put.
    LOST = "lost"  # Off the grid from an unscented point: the robot falls off.


class Planet:
    """The rectangular grid from (0, 0) to top_right, and where robots have been lost."""

    def __init__(self, top_right: Position) -> None:
        self.top_right = top_right
        self.scents: set[Position] = set()

    def is_on_grid(self, position: Position) -> bool:
        return (0 <= position.x <= self.top_right.x) and (0 <= position.y <= self.top_right.y)

    def resolve_move(self, current: Position, proposed: Position) -> MoveOutcome:
        """Decide whether a robot at `current` may go to `proposed`.

        A robot that would leave the grid from an unscented point is lost, and
        its last position (`current`) is scented. This method records that scent
        as well as returning the outcome. The scent belongs to the point, not to
        a direction, so it blocks falling off that point in any direction.
        """
        if self.is_on_grid(proposed):
            return MoveOutcome.ALLOWED
        elif current in self.scents:
            return MoveOutcome.IGNORED
        else:
            self.scents.add(current)
            return MoveOutcome.LOST

from enum import Enum


class Orientation(Enum):
    """A compass direction a robot can face, identified by its letter.

    Members are listed clockwise, so turning right is the next member and
    turning left is the previous one.
    """

    N = "N"
    E = "E"
    S = "S"
    W = "W"

    def left(self) -> "Orientation":
        """The direction 90 degrees anticlockwise from this one."""
        return self._turn(-1)

    def right(self) -> "Orientation":
        """The direction 90 degrees clockwise from this one."""
        return self._turn(1)

    @property
    def step(self) -> tuple[int, int]:
        """How x and y change when moving one grid point in this direction."""
        return _STEPS[self]

    def _turn(self, quarter_turns_clockwise: int) -> "Orientation":
        clockwise_order = list(Orientation)
        index = clockwise_order.index(self) + quarter_turns_clockwise
        return clockwise_order[index % len(clockwise_order)]


_STEPS: dict[Orientation, tuple[int, int]] = {
    Orientation.N: (0, 1),  # North is from (x, y) to (x, y + 1).
    Orientation.E: (1, 0),
    Orientation.S: (0, -1),
    Orientation.W: (-1, 0),
}

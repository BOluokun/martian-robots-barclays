from martian_robots.models.position import Position


class Planet:
    """The rectangular grid from (0, 0) to top_right, and where robots have been lost."""

    def __init__(self, top_right: Position) -> None:
        self.top_right = top_right
        self.scents: set[Position] = set()

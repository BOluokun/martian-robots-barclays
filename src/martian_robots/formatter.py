"""Turns robot results into the output lines the brief asks for, e.g. "3 3 N LOST"."""

from martian_robots.orchestrator import RobotResult

LOST_MARKER = "LOST"


def format_result(result: RobotResult) -> str:
    """Format one robot's final position and orientation, followed by LOST if it fell off."""
    line = f"{result.x} {result.y} {result.orientation}"
    if result.lost:
        line += f" {LOST_MARKER}"
    return line

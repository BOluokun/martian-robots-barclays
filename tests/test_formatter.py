from martian_robots.formatter import format_result
from martian_robots.orchestrator import RobotResult


def test_robot_on_the_grid_is_shown_as_position_and_orientation():
    assert format_result(RobotResult(x=1, y=1, orientation="E", lost=False)) == "1 1 E"


def test_lost_robot_has_lost_after_position_and_orientation():
    assert format_result(RobotResult(x=3, y=3, orientation="N", lost=True)) == "3 3 N LOST"

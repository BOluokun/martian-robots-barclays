from martian_robots.models import Orientation, Position, Robot


def test_new_robot_is_not_lost():
    robot = Robot(position=Position(1, 1), orientation=Orientation.E, instructions=[])

    assert robot.lost is False

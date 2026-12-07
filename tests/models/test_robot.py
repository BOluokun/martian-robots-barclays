from martian_robots.models import (
    Forward,
    Left,
    Orientation,
    Position,
    Right,
    Robot,
    RobotResult,
)
from martian_robots.parser import RobotSpec


def test_new_robot_is_not_lost():
    robot = Robot(position=Position(1, 1), orientation=Orientation.E, instructions=[])

    assert robot.lost is False


def test_create_uses_position_and_orientation_from_spec():
    robot = Robot.create(RobotSpec(x=3, y=2, orientation="N", instructions=""))

    assert robot.position == Position(3, 2)
    assert robot.orientation is Orientation.N


def test_create_turns_each_instruction_letter_into_its_command_in_order():
    robot = Robot.create(RobotSpec(x=1, y=1, orientation="E", instructions="RFLF"))

    assert [type(command) for command in robot.instructions] == [Right, Forward, Left, Forward]


def test_create_with_empty_instructions_gives_no_commands():
    robot = Robot.create(RobotSpec(x=1, y=1, orientation="E", instructions=""))

    assert robot.instructions == []


def test_result_for_reports_robots_position_and_orientation():
    robot = Robot(position=Position(2, 1), orientation=Orientation.W, instructions=[])

    assert Robot.result_for(robot) == RobotResult(x=2, y=1, orientation="W", lost=False)


def test_result_for_reports_lost_robot_as_lost():
    robot = Robot(position=Position(3, 3), orientation=Orientation.N, instructions=[])
    robot.lost = True

    assert Robot.result_for(robot) == RobotResult(x=3, y=3, orientation="N", lost=True)

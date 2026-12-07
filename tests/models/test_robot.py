import pytest

from martian_robots.models import (
    Forward,
    InvalidSetupError,
    Left,
    Orientation,
    Position,
    Right,
    Robot,
    RobotResult,
)
from martian_robots.parsed_input import RobotSpec


def test_new_robot_is_not_lost():
    robot = Robot(position=Position(1, 1), orientation=Orientation.E, instructions=[])

    assert robot.lost is False


def test_robot_with_99_instructions_is_valid():
    robot = Robot(position=Position(1, 1), orientation=Orientation.E, instructions=[Forward()] * 99)

    assert len(robot.instructions) == 99


def test_robot_with_100_instructions_is_rejected():
    # The brief says instruction strings are less than 100 characters.
    with pytest.raises(InvalidSetupError, match=r"100"):
        Robot(position=Position(1, 1), orientation=Orientation.E, instructions=[Forward()] * 100)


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


def test_next_command_gives_each_command_in_order_then_none():
    robot = Robot.create(RobotSpec(x=1, y=1, orientation="E", instructions="LRF"))

    commands = [robot.next_command() for _ in range(4)]

    assert [type(command) for command in commands[:3]] == [Left, Right, Forward]
    assert commands[3] is None


def test_next_command_for_robot_with_no_instructions_is_none():
    robot = Robot.create(RobotSpec(x=1, y=1, orientation="E", instructions=""))

    assert robot.next_command() is None


def test_lost_robot_has_no_next_command_even_with_instructions_left():
    robot = Robot.create(RobotSpec(x=1, y=1, orientation="E", instructions="FF"))
    robot.next_command()
    robot.lost = True

    assert robot.next_command() is None


def test_result_for_reports_robots_position_and_orientation():
    robot = Robot(position=Position(2, 1), orientation=Orientation.W, instructions=[])

    assert Robot.result_for(robot) == RobotResult(x=2, y=1, orientation="W", lost=False)


def test_result_for_reports_lost_robot_as_lost():
    robot = Robot(position=Position(3, 3), orientation=Orientation.N, instructions=[])
    robot.lost = True

    assert Robot.result_for(robot) == RobotResult(x=3, y=3, orientation="N", lost=True)

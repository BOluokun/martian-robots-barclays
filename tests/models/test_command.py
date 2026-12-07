import pytest

from martian_robots.models import Command, Forward, Left, Orientation, Position, Right


@pytest.mark.parametrize("command_class", [Left, Right, Forward])
def test_command_proposes_a_position_and_orientation(command_class):
    command = command_class()

    new_position, new_orientation = command.execute(Position(1, 1), Orientation.N)

    assert isinstance(command, Command)
    assert isinstance(new_position, Position)
    assert isinstance(new_orientation, Orientation)

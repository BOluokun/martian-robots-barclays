import pytest

from martian_robots.models import Command, Forward, Left, Orientation, Position, Right


@pytest.mark.parametrize("command_class", [Left, Right, Forward])
def test_command_proposes_a_position_and_orientation(command_class):
    command = command_class()

    new_position, new_orientation = command.execute(Position(1, 1), Orientation.N)

    assert isinstance(command, Command)
    assert isinstance(new_position, Position)
    assert isinstance(new_orientation, Orientation)


@pytest.mark.parametrize(
    ("letter", "command_class"), [("L", Left), ("R", Right), ("F", Forward)]
)
def test_command_for_gives_the_command_for_its_letter(letter, command_class):
    assert type(Command.command_for(letter)) is command_class


def test_command_for_unknown_letter_is_rejected_naming_it():
    with pytest.raises(ValueError, match=r"'X'"):
        Command.command_for("X")

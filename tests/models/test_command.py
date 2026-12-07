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
    ("facing", "after_left"),
    [
        (Orientation.N, Orientation.W),
        (Orientation.W, Orientation.S),
        (Orientation.S, Orientation.E),
        (Orientation.E, Orientation.N),
    ],
)
def test_left_turns_left_without_moving(facing, after_left):
    assert Left().execute(Position(2, 2), facing) == (Position(2, 2), after_left)


@pytest.mark.parametrize(
    ("facing", "after_right"),
    [
        (Orientation.N, Orientation.E),
        (Orientation.E, Orientation.S),
        (Orientation.S, Orientation.W),
        (Orientation.W, Orientation.N),
    ],
)
def test_right_turns_right_without_moving(facing, after_right):
    assert Right().execute(Position(2, 2), facing) == (Position(2, 2), after_right)


@pytest.mark.parametrize(
    ("facing", "new_position"),
    [
        (Orientation.N, Position(2, 3)),
        (Orientation.E, Position(3, 2)),
        (Orientation.S, Position(2, 1)),
        (Orientation.W, Position(1, 2)),
    ],
)
def test_forward_moves_one_point_in_the_direction_faced(facing, new_position):
    assert Forward().execute(Position(2, 2), facing) == (new_position, facing)


def test_forward_proposes_off_grid_positions_without_checking_bounds():
    # Whether the robot may actually move there is the Planet's decision.
    assert Forward().execute(Position(0, 0), Orientation.S) == (Position(0, -1), Orientation.S)


@pytest.mark.parametrize(
    ("letter", "command_class"), [("L", Left), ("R", Right), ("F", Forward)]
)
def test_command_for_gives_the_command_for_its_letter(letter, command_class):
    assert type(Command.command_for(letter)) is command_class


def test_letters_lists_every_known_command_letter():
    assert Command.letters() == ("L", "R", "F")


def test_command_for_unknown_letter_is_rejected_naming_it():
    with pytest.raises(ValueError, match=r"'X'"):
        Command.command_for("X")

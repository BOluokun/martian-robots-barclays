import pytest

from martian_robots.models import Orientation


def test_orientation_is_looked_up_by_its_compass_letter():
    assert [Orientation(letter) for letter in "NESW"] == [
        Orientation.N,
        Orientation.E,
        Orientation.S,
        Orientation.W,
    ]


@pytest.mark.parametrize(
    ("facing", "after_left"),
    [
        (Orientation.N, Orientation.W),
        (Orientation.W, Orientation.S),
        (Orientation.S, Orientation.E),
        (Orientation.E, Orientation.N),
    ],
)
def test_left_turns_90_degrees_anticlockwise(facing, after_left):
    assert facing.left() is after_left


@pytest.mark.parametrize(
    ("facing", "after_right"),
    [
        (Orientation.N, Orientation.E),
        (Orientation.E, Orientation.S),
        (Orientation.S, Orientation.W),
        (Orientation.W, Orientation.N),
    ],
)
def test_right_turns_90_degrees_clockwise(facing, after_right):
    assert facing.right() is after_right


@pytest.mark.parametrize(
    ("facing", "step"),
    [
        (Orientation.N, (0, 1)),
        (Orientation.E, (1, 0)),
        (Orientation.S, (0, -1)),
        (Orientation.W, (-1, 0)),
    ],
)
def test_step_is_the_change_in_x_and_y_when_moving_forward(facing, step):
    assert facing.step == step

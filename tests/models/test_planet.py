import pytest

from martian_robots.models import InvalidSetupError, MoveOutcome, Planet, Position


@pytest.fixture
def planet() -> Planet:
    return Planet(top_right=Position(5, 3))


def test_new_planet_has_no_scents(planet):
    assert planet.scents == set()


def test_planets_do_not_share_scents():
    first = Planet(top_right=Position(5, 3))
    second = Planet(top_right=Position(5, 3))

    first.scents.add(Position(5, 3))

    assert second.scents == set()


# --- size limits ------------------------------------------------------------


def test_largest_allowed_planet_is_valid():
    assert Planet(top_right=Position(50, 50)).top_right == Position(50, 50)


@pytest.mark.parametrize("top_right", [Position(51, 3), Position(5, 51)])
def test_top_right_coordinate_above_50_is_rejected(top_right):
    with pytest.raises(InvalidSetupError, match=r"51"):
        Planet(top_right=top_right)


@pytest.mark.parametrize("top_right", [Position(-1, 3), Position(5, -1)])
def test_negative_top_right_coordinate_is_rejected(top_right):
    with pytest.raises(InvalidSetupError, match=r"-1"):
        Planet(top_right=top_right)


# --- is_on_grid -------------------------------------------------------------


@pytest.mark.parametrize("position", [Position(0, 0), Position(5, 3), Position(0, 3), Position(5, 0)])
def test_corners_are_on_the_grid(planet, position):
    assert planet.is_on_grid(position)


@pytest.mark.parametrize("position", [Position(6, 3), Position(5, 4), Position(-1, 0), Position(0, -1)])
def test_points_just_past_each_edge_are_off_the_grid(planet, position):
    assert not planet.is_on_grid(position)


def test_single_cell_planet_has_only_the_origin_on_the_grid():
    planet = Planet(top_right=Position(0, 0))

    assert planet.is_on_grid(Position(0, 0))
    assert not planet.is_on_grid(Position(1, 0))
    assert not planet.is_on_grid(Position(0, 1))


# --- resolve_move -----------------------------------------------------------


def test_move_to_a_point_on_the_grid_is_allowed(planet):
    assert planet.resolve_move(Position(2, 2), Position(2, 3)) is MoveOutcome.ALLOWED
    assert planet.scents == set()


def test_turning_on_the_spot_is_allowed(planet):
    assert planet.resolve_move(Position(5, 3), Position(5, 3)) is MoveOutcome.ALLOWED


def test_move_off_the_grid_loses_robot_and_scents_its_last_position(planet):
    assert planet.resolve_move(Position(5, 3), Position(5, 4)) is MoveOutcome.LOST
    assert planet.scents == {Position(5, 3)}


def test_move_off_the_grid_from_a_scented_point_is_ignored(planet):
    planet.resolve_move(Position(5, 3), Position(5, 4))

    assert planet.resolve_move(Position(5, 3), Position(5, 4)) is MoveOutcome.IGNORED
    assert planet.scents == {Position(5, 3)}


def test_scent_blocks_falling_off_in_any_direction(planet):
    planet.resolve_move(Position(5, 3), Position(5, 4))  # Lost going north.

    assert planet.resolve_move(Position(5, 3), Position(6, 3)) is MoveOutcome.IGNORED  # East.


def test_scent_does_not_block_moves_that_stay_on_the_grid(planet):
    planet.resolve_move(Position(5, 3), Position(5, 4))

    assert planet.resolve_move(Position(5, 3), Position(4, 3)) is MoveOutcome.ALLOWED


def test_scent_only_protects_its_own_point(planet):
    planet.resolve_move(Position(5, 3), Position(5, 4))

    assert planet.resolve_move(Position(4, 3), Position(4, 4)) is MoveOutcome.LOST
    assert planet.scents == {Position(5, 3), Position(4, 3)}

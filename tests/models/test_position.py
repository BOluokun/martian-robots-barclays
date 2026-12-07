from martian_robots.models import Position


def test_positions_with_same_coordinates_are_equal():
    assert Position(2, 3) == Position(2, 3)


def test_positions_with_different_coordinates_are_not_equal():
    assert Position(2, 3) != Position(3, 2)


def test_positions_with_same_coordinates_count_once_in_a_set():
    assert {Position(1, 1), Position(1, 1), Position(0, 1)} == {Position(1, 1), Position(0, 1)}

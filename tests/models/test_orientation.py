from martian_robots.models import Orientation


def test_orientation_is_looked_up_by_its_compass_letter():
    assert [Orientation(letter) for letter in "NESW"] == [
        Orientation.N,
        Orientation.E,
        Orientation.S,
        Orientation.W,
    ]

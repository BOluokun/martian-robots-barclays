from martian_robots.models import Planet, Position


def test_new_planet_has_no_scents():
    planet = Planet(top_right=Position(5, 3))

    assert planet.scents == set()


def test_planets_do_not_share_scents():
    first = Planet(top_right=Position(5, 3))
    second = Planet(top_right=Position(5, 3))

    first.scents.add(Position(5, 3))

    assert second.scents == set()

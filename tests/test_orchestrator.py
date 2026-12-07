import pytest

from martian_robots.models import (
    InvalidSetupError,
    MoveOutcome,
    Orientation,
    Position,
    RobotResult,
)
from martian_robots.orchestrator import MartianRobots, MartianRobotsOutput
from martian_robots.parsed_input import ParsedInput, RobotSpec


def run(parsed_input: ParsedInput) -> MartianRobotsOutput:
    return MartianRobots(parsed_input).run()


def set_up(parsed_input: ParsedInput) -> MartianRobots:
    martian_robots = MartianRobots(parsed_input)
    martian_robots.setup()
    return martian_robots


def set_up_on_5_by_3_grid(*robots: RobotSpec) -> MartianRobots:
    return set_up(ParsedInput(top_right=(5, 3), robots=list(robots)))


# --- setup ------------------------------------------------------------------


def test_setup_creates_planet_with_top_right_from_input_and_no_scents():
    martian_robots = set_up(ParsedInput(top_right=(5, 3), robots=[]))

    assert martian_robots.planet.top_right == Position(5, 3)
    assert martian_robots.planet.scents == set()


def test_setup_creates_one_robot_per_input_robot_in_order():
    martian_robots = set_up(
        ParsedInput(
            top_right=(5, 3),
            robots=[
                RobotSpec(x=1, y=1, orientation="E", instructions=""),
                RobotSpec(x=3, y=2, orientation="N", instructions=""),
                RobotSpec(x=0, y=3, orientation="W", instructions=""),
            ],
        )
    )

    assert [(robot.position, robot.orientation) for robot in martian_robots.robots] == [
        (Position(1, 1), Orientation.E),
        (Position(3, 2), Orientation.N),
        (Position(0, 3), Orientation.W),
    ]


@pytest.mark.parametrize("x, y", [(6, 1), (1, 4), (-1, 0), (0, -1)])
def test_setup_rejects_robot_starting_off_the_grid_naming_which_robot(x, y):
    with pytest.raises(InvalidSetupError, match=r"robot 2"):
        set_up_on_5_by_3_grid(
            RobotSpec(x=1, y=1, orientation="E", instructions=""),
            RobotSpec(x=x, y=y, orientation="N", instructions=""),
        )


def test_setup_rejects_robot_with_too_many_instructions_naming_which_robot():
    with pytest.raises(InvalidSetupError, match=r"robot 1"):
        set_up_on_5_by_3_grid(RobotSpec(x=1, y=1, orientation="E", instructions="F" * 100))


# --- try_next_instruction ---------------------------------------------------


def test_forward_onto_the_grid_moves_the_robot():
    martian_robots = set_up_on_5_by_3_grid(RobotSpec(x=1, y=1, orientation="E", instructions="F"))
    robot = martian_robots.robots[0]

    assert martian_robots.try_next_instruction(robot) is MoveOutcome.ALLOWED
    assert (robot.position, robot.orientation, robot.lost) == (Position(2, 1), Orientation.E, False)


def test_turn_changes_orientation_without_moving():
    martian_robots = set_up_on_5_by_3_grid(RobotSpec(x=1, y=1, orientation="E", instructions="L"))
    robot = martian_robots.robots[0]

    assert martian_robots.try_next_instruction(robot) is MoveOutcome.ALLOWED
    assert (robot.position, robot.orientation) == (Position(1, 1), Orientation.N)


def test_forward_off_the_grid_loses_robot_at_its_last_position_and_leaves_scent():
    martian_robots = set_up_on_5_by_3_grid(RobotSpec(x=5, y=3, orientation="N", instructions="F"))
    robot = martian_robots.robots[0]

    assert martian_robots.try_next_instruction(robot) is MoveOutcome.LOST
    assert (robot.position, robot.orientation, robot.lost) == (Position(5, 3), Orientation.N, True)
    assert martian_robots.planet.scents == {Position(5, 3)}


def test_later_robot_ignores_move_off_the_grid_from_a_scented_point():
    martian_robots = set_up_on_5_by_3_grid(
        RobotSpec(x=5, y=3, orientation="N", instructions="F"),
        RobotSpec(x=5, y=3, orientation="N", instructions="F"),
    )
    first, second = martian_robots.robots
    martian_robots.try_next_instruction(first)

    assert martian_robots.try_next_instruction(second) is MoveOutcome.IGNORED
    assert (second.position, second.orientation, second.lost) == (Position(5, 3), Orientation.N, False)


def test_robot_with_no_instructions_left_is_unchanged():
    martian_robots = set_up_on_5_by_3_grid(RobotSpec(x=1, y=1, orientation="E", instructions=""))
    robot = martian_robots.robots[0]

    assert martian_robots.try_next_instruction(robot) is None
    assert (robot.position, robot.orientation, robot.lost) == (Position(1, 1), Orientation.E, False)


def test_try_next_instruction_before_setup_is_rejected():
    martian_robots = MartianRobots(ParsedInput(top_right=(5, 3), robots=[]))
    robot = set_up_on_5_by_3_grid(RobotSpec(x=1, y=1, orientation="E", instructions="F")).robots[0]

    with pytest.raises(RuntimeError, match=r"setup"):
        martian_robots.try_next_instruction(robot)


# --- run --------------------------------------------------------------------


def test_run_carries_out_every_instruction_of_every_robot_in_turn():
    # The example from the brief: the second robot is lost and leaves a scent
    # at (3, 3) that stops the third robot falling off there.
    parsed_input = ParsedInput(
        top_right=(5, 3),
        robots=[
            RobotSpec(x=1, y=1, orientation="E", instructions="RFRFRFRF"),
            RobotSpec(x=3, y=2, orientation="N", instructions="FRRFLLFFRRFLL"),
            RobotSpec(x=0, y=3, orientation="W", instructions="LLFFFLFLFL"),
        ],
    )

    assert run(parsed_input).robots == [
        RobotResult(x=1, y=1, orientation="E", lost=False),
        RobotResult(x=3, y=3, orientation="N", lost=True),
        RobotResult(x=2, y=3, orientation="S", lost=False),
    ]


def test_lost_robot_stops_at_its_last_position_and_ignores_remaining_instructions():
    parsed_input = ParsedInput(
        top_right=(5, 3),
        robots=[RobotSpec(x=0, y=0, orientation="S", instructions="FLFFF")],
    )

    assert run(parsed_input).robots == [RobotResult(x=0, y=0, orientation="S", lost=True)]


def test_no_robots_gives_no_results():
    assert run(ParsedInput(top_right=(5, 3), robots=[])) == MartianRobotsOutput(robots=[])


def test_robot_with_no_instructions_ends_where_it_started():
    parsed_input = ParsedInput(
        top_right=(5, 3),
        robots=[RobotSpec(x=2, y=1, orientation="W", instructions="")],
    )

    assert run(parsed_input) == MartianRobotsOutput(
        robots=[RobotResult(x=2, y=1, orientation="W", lost=False)]
    )


def test_gives_one_result_per_robot_in_input_order():
    parsed_input = ParsedInput(
        top_right=(5, 3),
        robots=[
            RobotSpec(x=0, y=0, orientation="N", instructions=""),
            RobotSpec(x=5, y=3, orientation="S", instructions=""),
            RobotSpec(x=1, y=2, orientation="E", instructions=""),
        ],
    )

    assert run(parsed_input).robots == [
        RobotResult(x=0, y=0, orientation="N", lost=False),
        RobotResult(x=5, y=3, orientation="S", lost=False),
        RobotResult(x=1, y=2, orientation="E", lost=False),
    ]

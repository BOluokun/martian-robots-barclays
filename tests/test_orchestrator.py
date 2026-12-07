from martian_robots.orchestrator import MartianRobots, MartianRobotsOutput, RobotResult
from martian_robots.parser import ParsedInput, RobotSpec


def run(parsed_input: ParsedInput) -> MartianRobotsOutput:
    return MartianRobots(parsed_input).run()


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

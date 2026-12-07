import pytest

from martian_robots.parser import ParseError, ParsedInput, Parser, RobotSpec

SAMPLE_INPUT = """\
5 3
1 1 E
RFRFRFRF
3 2 N
FRRFLLFFRRFLL
0 3 W
LLFFFLFLFL
"""


def parse(text: str) -> ParsedInput:
    return Parser().parse(text)


# --- Well-formed input ------------------------------------------------------


def test_parses_sample_input():
    assert parse(SAMPLE_INPUT) == ParsedInput(
        top_right=(5, 3),
        robots=[
            RobotSpec(x=1, y=1, orientation="E", instructions="RFRFRFRF"),
            RobotSpec(x=3, y=2, orientation="N", instructions="FRRFLLFFRRFLL"),
            RobotSpec(x=0, y=3, orientation="W", instructions="LLFFFLFLFL"),
        ],
    )


def test_input_without_trailing_newline_parses_the_same():
    assert parse(SAMPLE_INPUT.rstrip("\n")) == parse(SAMPLE_INPUT)


def test_windows_line_endings_parse_the_same():
    assert parse(SAMPLE_INPUT.replace("\n", "\r\n")) == parse(SAMPLE_INPUT)


def test_grid_with_no_robots_gives_empty_robot_list():
    assert parse("5 3\n") == ParsedInput(top_right=(5, 3), robots=[])


def test_single_cell_grid_is_valid():
    assert parse("0 0\n0 0 N\nLRF\n") == ParsedInput(
        top_right=(0, 0),
        robots=[RobotSpec(x=0, y=0, orientation="N", instructions="LRF")],
    )


def test_largest_allowed_grid_is_valid():
    assert parse("50 50\n50 50 S\nF\n").top_right == (50, 50)


def test_lowercase_orientation_and_instructions_are_normalised_to_uppercase():
    assert parse("5 3\n1 1 e\nrflf\n").robots == [
        RobotSpec(x=1, y=1, orientation="E", instructions="RFLF"),
    ]


def test_empty_instruction_line_means_no_instructions():
    # Line 3 is present but empty; the final newline just terminates it.
    assert parse("5 3\n1 1 E\n\n").robots == [
        RobotSpec(x=1, y=1, orientation="E", instructions=""),
    ]


def test_longest_allowed_instruction_string_is_valid():
    instructions = "F" * 99
    assert parse(f"5 3\n1 1 E\n{instructions}\n").robots[0].instructions == instructions


# --- Grid line errors -------------------------------------------------------


@pytest.mark.parametrize("grid_line", ["", "5", "5 3 1", "a 3", "5 b"])
def test_malformed_grid_line_is_rejected(grid_line):
    with pytest.raises(ParseError, match=r"line 1"):
        parse(f"{grid_line}\n")


def test_empty_input_is_rejected():
    with pytest.raises(ParseError):
        parse("")


@pytest.mark.parametrize("grid_line", ["51 3", "5 51"])
def test_grid_coordinate_above_50_is_rejected(grid_line):
    with pytest.raises(ParseError, match=r"line 1"):
        parse(f"{grid_line}\n")


@pytest.mark.parametrize("grid_line", ["-1 3", "5 -1"])
def test_negative_grid_coordinate_is_rejected(grid_line):
    with pytest.raises(ParseError, match=r"line 1"):
        parse(f"{grid_line}\n")


# --- Robot position line errors ---------------------------------------------


@pytest.mark.parametrize("position_line", ["1 1", "1 E", "x 1 E", "1 y E", "1 1 E N"])
def test_malformed_position_line_is_rejected(position_line):
    with pytest.raises(ParseError, match=r"line 2"):
        parse(f"5 3\n{position_line}\nF\n")


def test_unknown_orientation_is_rejected_naming_it():
    with pytest.raises(ParseError, match=r"line 2.*'X'|'X'.*line 2"):
        parse("5 3\n1 1 X\nF\n")


def test_position_line_without_instruction_line_is_rejected():
    with pytest.raises(ParseError, match=r"line 2"):
        parse("5 3\n1 1 E\n")


# --- Instruction line errors ------------------------------------------------


def test_unknown_command_is_rejected_naming_it():
    with pytest.raises(ParseError, match=r"line 3.*'X'|'X'.*line 3"):
        parse("5 3\n1 1 E\nFFX\n")


def test_instruction_string_of_100_characters_is_rejected():
    with pytest.raises(ParseError, match=r"line 3"):
        parse(f"5 3\n1 1 E\n{'F' * 100}\n")


def test_error_in_a_later_robot_reports_that_robots_line():
    text = SAMPLE_INPUT.replace("FRRFLLFFRRFLL", "FRRFLLQ")
    with pytest.raises(ParseError, match=r"line 5"):
        parse(text)

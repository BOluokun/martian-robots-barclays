"""End-to-end tests: run the real command-line tool on input files and check what it prints.

Examples live in examples/ as <name>.in plus either:
    <name>.out  the exact expected output, or
    <name>.err  text the error message must contain (the run must fail and print nothing).
Every expected output was worked out by (Claude's) hand from the rules in the brief.

The stress tests generate large inputs and check properties that must hold whatever
the robots do, so their expectations don't depend on the code under test.
"""

import random
import subprocess
import sys
import time
from pathlib import Path

import pytest

EXAMPLES_DIR = Path(__file__).parent / "examples"
EXAMPLE_INPUTS = sorted(EXAMPLES_DIR.glob("*.in"))

MAX_COORDINATE = 50
MAX_INSTRUCTIONS = 99


def run_cli(input_file: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "martian_robots", "-f", str(input_file)],
        capture_output=True,
        text=True,
        check=False,
    )


def write_input(tmp_path: Path, top_right: tuple[int, int], robots: list[str]) -> Path:
    """Write an input file; each robot is "x y O\\ninstructions"."""
    input_file = tmp_path / "input.txt"
    input_file.write_text(f"{top_right[0]} {top_right[1]}\n" + "".join(f"{r}\n" for r in robots))
    return input_file


# --- Examples from files ----------------------------------------------------


def test_examples_were_found():
    assert EXAMPLE_INPUTS, f"no *.in files in {EXAMPLES_DIR}"


@pytest.mark.parametrize("input_file", EXAMPLE_INPUTS, ids=lambda path: path.stem)
def test_example(input_file):
    expected_output = input_file.with_suffix(".out")
    expected_error = input_file.with_suffix(".err")
    assert expected_output.exists() != expected_error.exists(), (
        f"{input_file.name} needs exactly one of {expected_output.name} or {expected_error.name}"
    )

    result = run_cli(input_file)

    if expected_output.exists():
        assert result.stderr == ""
        assert result.returncode == 0
        assert result.stdout.splitlines() == expected_output.read_text().splitlines()
    else:
        assert result.returncode != 0
        assert result.stdout == ""
        assert expected_error.read_text().strip() in result.stderr
        assert "Traceback" not in result.stderr


# --- Stress tests -----------------------------------------------------------


def test_many_random_robots_on_the_largest_planet(tmp_path):
    """1,000 robots with random starts and the longest allowed random instructions.

    Whatever they do, every result must obey the rules:
    - robots that aren't lost end on the grid;
    - a lost robot is reported on the edge it fell off, facing off the grid;
    - no two robots are lost from the same point, because the first one's scent
      stops the rest.
    """
    rng = random.Random(1234)  # Fixed seed so a failure can be reproduced.
    robot_count = 1000
    robots = [
        f"{rng.randint(0, MAX_COORDINATE)} {rng.randint(0, MAX_COORDINATE)} {rng.choice('NESW')}\n"
        + "".join(rng.choice("LRF") for _ in range(MAX_INSTRUCTIONS))
        for _ in range(robot_count)
    ]
    input_file = write_input(tmp_path, (MAX_COORDINATE, MAX_COORDINATE), robots)

    started = time.perf_counter()
    result = run_cli(input_file)
    elapsed = time.perf_counter() - started

    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert len(lines) == robot_count

    lost_positions = []
    for line in lines:
        x, y, orientation, *lost = line.split()
        x, y = int(x), int(y)
        assert 0 <= x <= MAX_COORDINATE and 0 <= y <= MAX_COORDINATE, line
        if lost:
            assert lost == ["LOST"], line
            facing_off_the_edge = {
                "N": y == MAX_COORDINATE,
                "S": y == 0,
                "E": x == MAX_COORDINATE,
                "W": x == 0,
            }
            assert facing_off_the_edge[orientation], line
            lost_positions.append((x, y))

    assert lost_positions, "expected some robots to fall off; the test isn't exercising scents"
    assert len(lost_positions) == len(set(lost_positions)), "two robots were lost from the same point"
    # Generous bound: ~100,000 instructions should take well under a second.
    assert elapsed < 10, f"took {elapsed:.1f}s"


def test_robots_queueing_to_fall_off_the_same_point(tmp_path):
    """200 robots all march north off the same point: only the first is lost."""
    robot_count = 200
    robots = ["25 0 N\n" + "F" * MAX_INSTRUCTIONS] * robot_count
    input_file = write_input(tmp_path, (MAX_COORDINATE, MAX_COORDINATE), robots)

    result = run_cli(input_file)

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["25 50 N LOST"] + ["25 50 N"] * (robot_count - 1)


def test_scents_on_every_edge_point_stop_all_later_robots_falling_off(tmp_path):
    """Lose one robot off every edge point of a 5 x 3 planet, then send a second
    wave over the same edges: none of the second wave is lost."""
    max_x, max_y = 5, 3
    edges = (
        [(x, max_y, "N") for x in range(max_x + 1)]
        + [(x, 0, "S") for x in range(max_x + 1)]
        + [(max_x, y, "E") for y in range(max_y + 1)]
        + [(0, y, "W") for y in range(max_y + 1)]
    )
    wave = [f"{x} {y} {facing}\nF" for x, y, facing in edges]
    # Corner points appear twice in a wave (e.g. (5, 3) facing N and facing E), so
    # the second robot at a corner already finds its scent: count unique points.
    unique_edge_points = {(x, y) for x, y, _ in edges}
    input_file = write_input(tmp_path, (max_x, max_y), wave + wave)

    result = run_cli(input_file)

    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    first_wave, second_wave = lines[: len(wave)], lines[len(wave):]
    assert sum(line.endswith("LOST") for line in first_wave) == len(unique_edge_points)
    assert not any(line.endswith("LOST") for line in second_wave)
    assert second_wave == [f"{x} {y} {facing}" for x, y, facing in edges]

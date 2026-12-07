import io
import subprocess
import sys

import pytest

from martian_robots.__main__ import main

# Robots with empty instruction lines stay where they start, so these tests
# check input handling and output format without depending on movement.
STATIONARY_INPUT = """\
5 3
1 1 E

3 2 N

"""

STATIONARY_OUTPUT = ["1 1 E", "3 2 N"]

# The example from the brief.
SAMPLE_INPUT = """\
5 3
1 1 E
RFRFRFRF
3 2 N
FRRFLLFFRRFLL
0 3 W
LLFFFLFLFL
"""

SAMPLE_OUTPUT = ["1 1 E", "3 3 N LOST", "2 3 S"]


@pytest.fixture
def stdin(monkeypatch):
    """Replace stdin with the given text."""

    def set_stdin(text: str) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return set_stdin


def test_reads_stdin_by_default(stdin, capsys):
    stdin(STATIONARY_INPUT)

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == STATIONARY_OUTPUT


def test_reads_file_given_with_f_flag_instead_of_stdin(stdin, tmp_path, capsys):
    input_file = tmp_path / "input.txt"
    input_file.write_text(STATIONARY_INPUT)
    stdin("9 9\n")  # Must be ignored when -f is given.

    exit_code = main(["-f", str(input_file)])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == STATIONARY_OUTPUT


def test_ignores_byte_order_mark_on_stdin(stdin, capsys):
    # Windows PowerShell adds a BOM when piping text into a program.
    stdin("\ufeff" + STATIONARY_INPUT)

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == STATIONARY_OUTPUT


def test_ignores_byte_order_mark_in_file(tmp_path, capsys):
    # Notepad and PowerShell's Out-File can save UTF-8 with a BOM.
    input_file = tmp_path / "input.txt"
    input_file.write_text(STATIONARY_INPUT, encoding="utf-8-sig")

    exit_code = main(["-f", str(input_file)])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == STATIONARY_OUTPUT


def test_input_with_no_robots_prints_nothing(stdin, capsys):
    stdin("5 3\n")

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out == ""


def test_sample_from_the_brief_gives_expected_output(stdin, capsys):
    stdin(SAMPLE_INPUT)

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == SAMPLE_OUTPUT


def test_invalid_input_reports_error_on_stderr_and_prints_nothing(stdin, capsys):
    stdin("5 3\n1 1 E\nFFX\n")

    exit_code = main([])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert captured.out == ""
    assert "line 3" in captured.err


def test_planet_too_large_reports_error_on_stderr_and_prints_nothing(stdin, capsys):
    stdin("51 3\n1 1 E\nF\n")

    exit_code = main([])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert captured.out == ""
    assert "51" in captured.err
    assert "Traceback" not in captured.err


def test_robot_starting_off_the_grid_reports_error_and_prints_nothing(stdin, capsys):
    # The first robot is valid, but nothing is printed because the input is rejected
    # before any robot runs.
    stdin("5 3\n1 1 E\nF\n6 1 N\nF\n")

    exit_code = main([])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert captured.out == ""
    assert "robot 2" in captured.err
    assert "Traceback" not in captured.err


def test_missing_input_file_reports_error_without_traceback(tmp_path, capsys):
    missing_file = tmp_path / "does-not-exist.txt"

    exit_code = main(["-f", str(missing_file)])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert captured.out == ""
    assert "does-not-exist.txt" in captured.err
    assert "Traceback" not in captured.err


def test_runs_as_python_module():
    result = subprocess.run(
        [sys.executable, "-m", "martian_robots"],
        input=STATIONARY_INPUT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.splitlines() == STATIONARY_OUTPUT

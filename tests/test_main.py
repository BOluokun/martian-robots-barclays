import io
import subprocess
import sys

import pytest

from martian_robots.__main__ import main

SAMPLE_INPUT = """\
5 3
1 1 E
RFRFRFRF
3 2 N
FRRFLLFFRRFLL
0 3 W
LLFFFLFLFL
"""

SAMPLE_OUTPUT = [
    "Creating planet with top right corner 5,3 and bottom left corner 0,0",
    "Creating robot with starting position 1,1 and orientation E and instructions RFRFRFRF",
    "Creating robot with starting position 3,2 and orientation N and instructions FRRFLLFFRRFLL",
    "Creating robot with starting position 0,3 and orientation W and instructions LLFFFLFLFL",
]


@pytest.fixture
def stdin(monkeypatch):
    """Replace stdin with the given text."""

    def set_stdin(text: str) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return set_stdin


def test_reads_stdin_by_default(stdin, capsys):
    stdin(SAMPLE_INPUT)

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == SAMPLE_OUTPUT


def test_reads_file_given_with_f_flag_instead_of_stdin(stdin, tmp_path, capsys):
    input_file = tmp_path / "input.txt"
    input_file.write_text(SAMPLE_INPUT)
    stdin("9 9\n")  # Must be ignored when -f is given.

    exit_code = main(["-f", str(input_file)])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == SAMPLE_OUTPUT


def test_ignores_byte_order_mark_on_stdin(stdin, capsys):
    # Windows PowerShell adds a BOM when piping text into a program.
    stdin("﻿" + SAMPLE_INPUT)

    exit_code = main([])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == SAMPLE_OUTPUT


def test_ignores_byte_order_mark_in_file(tmp_path, capsys):
    # Notepad and PowerShell's Out-File can save UTF-8 with a BOM.
    input_file = tmp_path / "input.txt"
    input_file.write_text(SAMPLE_INPUT, encoding="utf-8-sig")

    exit_code = main(["-f", str(input_file)])

    assert exit_code == 0
    assert capsys.readouterr().out.splitlines() == SAMPLE_OUTPUT


def test_invalid_input_reports_error_on_stderr_and_prints_nothing(stdin, capsys):
    stdin("5 3\n1 1 E\nFFX\n")

    exit_code = main([])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert captured.out == ""
    assert "line 3" in captured.err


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
        input=SAMPLE_INPUT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.splitlines() == SAMPLE_OUTPUT

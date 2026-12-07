"""Command-line entry point: `python -m martian_robots` or `martian-robots`.

Reads the input from stdin, or from a file given with -f, and reports what
would be created from it.
"""

import argparse
import sys

from martian_robots.parser import ParsedInput, ParseError, Parser

EXIT_OK = 0
EXIT_ERROR = 1
BYTE_ORDER_MARK = "﻿"


def main(argv: list[str] | None = None) -> int:
    """Run the command-line tool and return its exit code."""
    args = _parse_arguments(argv)

    try:
        text = _read_input(args.file)
    except OSError as error:
        _report_error(f"cannot read input file {args.file}: {error.strerror}")
        return EXIT_ERROR

    try:
        parsed = Parser().parse(text)
    except ParseError as error:
        _report_error(str(error))
        return EXIT_ERROR

    _print_creation_steps(parsed)
    return EXIT_OK


def _parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="martian-robots",
        description="Move robots around a rectangular grid on Mars.",
    )
    parser.add_argument(
        "-f",
        "--file",
        metavar="PATH",
        help="read the input from this file instead of stdin",
    )
    return parser.parse_args(argv)


def _read_input(path: str | None) -> str:
    if path is None:
        text = sys.stdin.read()
    else:
        with open(path, encoding="utf-8") as input_file:
            text = input_file.read()
    # Windows tools (PowerShell pipes, Notepad) often prefix text with a byte-order mark.
    return text.removeprefix(BYTE_ORDER_MARK)


def _print_creation_steps(parsed: ParsedInput) -> None:
    max_x, max_y = parsed.top_right
    print(
        f"Creating planet with top right corner {max_x},{max_y} "
        "and bottom left corner 0,0"
    )
    for robot in parsed.robots:
        print(
            f"Creating robot with starting position {robot.x},{robot.y} "
            f"and orientation {robot.orientation} "
            f"and instructions {robot.instructions}"
        )


def _report_error(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())

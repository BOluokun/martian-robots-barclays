# Martian Robots

My solution to the Martian Robots technical test in Python. No runtime dependencies.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Run

Reads stdin by default, or a file with `-f`:

```bash
martian-robots -f tests/end_to_end/examples/sample_from_brief.in
python -m martian_robots < tests/end_to_end/examples/sample_from_brief.in
```

Prints one line per robot, e.g. `3 3 N LOST`. Invalid input prints an error naming the line or robot to stderr, exits with 1, and prints no results.

## Test

```bash
pytest                                # Run whole test suite
pytest tests/models/test_planet.py    # Run specific test
```

- `tests/` and `tests/models/`: unit tests per module.
- `tests/end_to_end/`: runs the real CLI on each `examples/*.in` and compares with `.out` (expected output) or `.err` (expected error text). Add a case by adding a file pair. Also stress tests, e.g. 1,000 random robots on a 50x50 grid checked against rules that must always hold.

## Design

`Parser` → `MartianRobots` (orchestrator) → `format_result`

- **Parser** checks format only (line structure, integers, known letters).
- **Commands** (`L`, `R`, `F`) only *propose* a new position and orientation.
- **Planet** decides each proposed move: allowed, ignored (off the grid from a scented point) or lost (leaves a scent). It also checks its own size.
- **Robot** holds its state and its commands, and checks its instruction count.

Because the Planet applies the grid and scent rules, a new command gets them for free. Adding one is a `Command` subclass plus one entry in `_COMMANDS_BY_LETTER` in `models/command.py`; the parser reads the valid letters from there.

## Assumptions

- A scent belongs to the grid point: it blocks falling off that point in any direction, but moves that stay on the grid are allowed.
- A lost robot reports its last on-grid position and ignores its remaining instructions.
- Robots don't interact: they can share a cell (the brief doesn't say otherwise).
- All input is validated before any robot moves, so an error means no partial output.
- Input rules:
  - Grid coordinates are 0–50 (`0 0`, a single cell, is valid).
  - Robots must start on the grid.
  - Instructions must be fewer than 100.
  - An empty instruction line means no instructions.
  - Input is case-insensitive.
  - Unknown letters are rejected, not skipped.
  - A robot position with no instruction line is an error.
  - Windows line endings and a leading byte-order mark (added by PowerShell pipes) are accepted.
  - Blank lines between robots are not.

## Extension: robots in each other's way

Not implemented. Once a robot finishes, it stays on the grid, so later robots could meet it. Options for what happens then:

1. **Ignore**: robots pass through each other (current behaviour).
2. **Block**: the move is ignored, like a scent.
3. **Collide**: the moving robot is lost and leaves a scent.
4. **Push**: the stationary robot is shoved one cell, possibly off the edge.

This fits the current design as a pluggable policy:
- The Planet tracks where finished robots stand.
- `resolve_move` asks the policy what happens when the proposed cell is occupied, which may need a new `BLOCKED` outcome.
- A CLI flag (e.g. `--on-collision block`) picks the policy.

## With more time

- Tolerate blank lines and extra whitespace.
- Setup errors name the input line instead of the robot number (`RobotSpec` would carry its line number).
- The collision extension above.

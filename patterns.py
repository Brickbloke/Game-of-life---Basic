"""Pattern library. Each pattern is a list of (x, y) offsets from its top-left."""
from __future__ import annotations


def _parse(art: str) -> list[tuple[int, int]]:
    """Turn ASCII art ('O' = alive, '.' = dead) into (x, y) offsets."""
    return [(x, y)
            for y, line in enumerate(art.strip().splitlines())
            for x, ch in enumerate(line.strip())
            if ch == "O"]


GLIDER = [(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)]

LWSS = _parse("""
.O..O
O....
O...O
OOOO.
""")

PULSAR = _parse("""
..OOO...OOO..
.............
O....O.O....O
O....O.O....O
O....O.O....O
..OOO...OOO..
.............
..OOO...OOO..
O....O.O....O
O....O.O....O
O....O.O....O
.............
..OOO...OOO..
""")

GOSPER_GUN = _parse("""
........................O...........
......................O.O...........
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO..............
OO........O...O.OO....O.O...........
..........O.....O.......O...........
...........O...O....................
............OO......................
""")

R_PENTOMINO = _parse("""
.OO
OO.
.O.
""")

DIEHARD = _parse("""
......O.
OO......
.O...OOO
""")

ACORN = _parse("""
.O.....
...O...
OO..OOO
""")

# Ordered so that keys 1..7 select them in turn.
PATTERNS: list[tuple[str, list[tuple[int, int]]]] = [
    ("Glider", GLIDER),
    ("LWSS", LWSS),
    ("Pulsar", PULSAR),
    ("Gosper glider gun", GOSPER_GUN),
    ("R-pentomino", R_PENTOMINO),
    ("Diehard", DIEHARD),
    ("Acorn", ACORN),
]

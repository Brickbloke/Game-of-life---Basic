"""Conway's Game of Life rules (B3/S23) on a toroidal grid.

A grid is a list of rows; each row is a list of ints (1 = alive, 0 = dead).
Indexing is grid[y][x]. Nothing in this module needs pygame.
"""
from __future__ import annotations

import random
from typing import Iterable, Optional

Grid = list[list[int]]


def new_grid(cols: int, rows: int) -> Grid:
    """Return an empty (all dead) grid."""
    return [[0] * cols for _ in range(rows)]


def step(grid: Grid) -> Grid:
    """Return the next generation. The input grid is never modified.

    Rules (B3/S23):
      * a live cell with 2 or 3 live neighbours survives
      * a dead cell with exactly 3 live neighbours is born
      * every other cell is dead in the next generation

    The world is a torus: the neighbours of an edge cell wrap around.
    """
    rows = len(grid)
    cols = len(grid[0])
    out: Grid = []
    for y in range(rows):
        up = grid[y - 1]            # -1 wraps to the last row (Python)
        mid = grid[y]
        down = grid[(y + 1) % rows]
        new_row = []
        for x in range(cols):
            left = (x - 1) % cols    # wraps at both edges
            right = (x + 1) % cols
            n = (up[left] + up[x] + up[right] +
                 mid[left] + mid[right] +
                 down[left] + down[x] + down[right])
            # n == 3 -> alive regardless (birth or survival);
            # n == 2 -> alive only if it already was.
            new_row.append(1 if n == 3 or (n == 2 and mid[x]) else 0)
        out.append(new_row)
    return out


def population(grid: Grid) -> int:
    """Number of live cells."""
    return sum(map(sum, grid))


def random_grid(cols: int, rows: int, density: float = 0.2,
                rng: Optional[random.Random] = None) -> Grid:
    """Random soup. Pass a seeded random.Random for reproducible results."""
    rng = rng or random.Random()
    return [[1 if rng.random() < density else 0 for _ in range(cols)]
            for _ in range(rows)]


def stamp(grid: Grid, offsets: Iterable[tuple[int, int]], x: int, y: int) -> list[tuple[int, int]]:
    """Set cells at (x+dx, y+dy) alive, wrapping at the edges. Mutates `grid`.

    Returns the list of cells that were set so callers can track extra state.
    """
    rows, cols = len(grid), len(grid[0])
    placed = []
    for dx, dy in offsets:
        cx, cy = (x + dx) % cols, (y + dy) % rows
        grid[cy][cx] = 1
        placed.append((cx, cy))
    return placed


def alive_cells(grid: Grid) -> set[tuple[int, int]]:
    """Set of (x, y) coordinates of all live cells."""
    return {(x, y) for y, row in enumerate(grid) for x, v in enumerate(row) if v}

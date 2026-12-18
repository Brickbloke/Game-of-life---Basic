#!/usr/bin/env python3
"""Conway's Game of Life - game loop, input, rendering and HUD.

    python3 main.py                              # interactive window
    python3 main.py --headless --ticks 500 --seed 1   # no window, for verification
"""
from __future__ import annotations

import argparse
import random
import sys

import life
import patterns

DEFAULT_COLS, DEFAULT_ROWS = 80, 60
DEFAULT_WINDOW = (960, 720)
SPEEDS = [1, 2, 3, 5, 10, 15, 20, 30, 45, 60]   # generations per second
DEFAULT_SPEED = 10
FPS = 60
MAX_STEPS_PER_FRAME = 4        # keeps the UI responsive if the CPU can't keep up

BG = (12, 14, 20)
GRID_LINE = (28, 32, 44)
NEWBORN = (210, 255, 225)      # age shading: bright when new...
OLD = (30, 140, 85)            # ...dimmer when old
PLAIN = (90, 255, 150)
AGE_SPAN = 40                  # generations until a cell reaches the "old" colour


# --------------------------------------------------------------------------
# Headless mode
# --------------------------------------------------------------------------
def run_headless(ticks: int, seed: int | None, cols: int, rows: int) -> int:
    """Run a random soup for `ticks` generations and print the result."""
    if seed is None:
        seed = random.randrange(2**32)
    grid = life.random_grid(cols, rows, 0.2, random.Random(seed))
    start = life.population(grid)
    for _ in range(ticks):
        grid = life.step(grid)
    print(f"seed {seed}")
    print(f"generation {ticks}  population {start} -> {life.population(grid)}")
    return 0


# --------------------------------------------------------------------------
# Interactive game state (kept separate from drawing code)
# --------------------------------------------------------------------------
class Game:
    def __init__(self, cols: int, rows: int, seed: int | None):
        self.cols, self.rows = cols, rows
        self.rng = random.Random(seed)
        self.grid = life.new_grid(cols, rows)
        self.ages = life.new_grid(cols, rows)   # generations each live cell has lived
        self.generation = 0
        self.population = 0
        self.running = False
        self.speed_idx = SPEEDS.index(DEFAULT_SPEED)
        self.pattern_name = "Empty"
        self.show_grid = True
        self.show_age = True

    @property
    def speed(self) -> int:
        return SPEEDS[self.speed_idx]

    def step_once(self) -> None:
        self.grid = life.step(self.grid)        # pure: returns a new grid
        # Age bookkeeping: survivors get older, newborns start at 1, dead reset to 0.
        self.ages = [[(a + 1) if c else 0 for a, c in zip(arow, crow)]
                     for arow, crow in zip(self.ages, self.grid)]
        self.generation += 1
        self.population = life.population(self.grid)

    def set_cell(self, x: int, y: int, alive: bool) -> None:
        if 0 <= x < self.cols and 0 <= y < self.rows:
            self.grid[y][x] = 1 if alive else 0
            self.ages[y][x] = 1 if alive else 0

    def clear(self) -> None:
        self.grid = life.new_grid(self.cols, self.rows)
        self.ages = life.new_grid(self.cols, self.rows)
        self.generation = 0
        self.population = 0
        self.pattern_name = "Empty"

    def soup(self) -> None:
        self.grid = life.random_grid(self.cols, self.rows, 0.2, self.rng)
        self.ages = [[1 if c else 0 for c in row] for row in self.grid]
        self.generation = 0
        self.population = life.population(self.grid)
        self.pattern_name = "Random soup"

    def stamp(self, index: int, x: int, y: int) -> None:
        name, offsets = patterns.PATTERNS[index]
        for cx, cy in life.stamp(self.grid, offsets, x, y):
            self.ages[cy][cx] = 1
        self.population = life.population(self.grid)
        self.pattern_name = name

    def paint_line(self, a: tuple[int, int], b: tuple[int, int], alive: bool) -> None:
        """Paint every cell on the straight line a->b so fast drags have no gaps."""
        (x0, y0), (x1, y1) = a, b
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.set_cell(round(x0 + (x1 - x0) * i / n),
                          round(y0 + (y1 - y0) * i / n), alive)
        self.population = life.population(self.grid)
        self.pattern_name = "Freehand"


def lerp(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# --------------------------------------------------------------------------
# Interactive mode
# --------------------------------------------------------------------------
def run_gui(cols: int, rows: int, size: tuple[int, int], seed: int | None) -> int:
    try:
        import pygame
    except ImportError:
        print("Pygame is required for the window:  pip install pygame", file=sys.stderr)
        return 1

    pygame.init()
    width, height = size
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Conway's Game of Life")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono,monospace", 16)

    game = Game(cols, rows, seed)
    # Largest whole-pixel cell that fits; centre the board in the window.
    cell = max(1, min(width // cols, height // rows))
    ox, oy = (width - cell * cols) // 2, (height - cell * rows) // 2

    def to_cell(pos):
        return (pos[0] - ox) // cell, (pos[1] - oy) // cell

    # Keys 1-7 stamp patterns. pygame's K_1..K_7 are consecutive ints.
    key_to_pattern = {pygame.K_1 + i: i for i in range(len(patterns.PATTERNS))}

    brush = None          # True = drawing, False = erasing, None = not dragging
    last_cell = None
    accumulator = 0.0     # fractional generations owed to the simulation

    hint = ("LMB draw  RMB erase  Space play/pause  N step  C clear  R soup  "
            "G grid  A age shading  +/- speed  1-7 patterns  Q quit")

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # ---- input ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                k = event.key
                if k == pygame.K_q:
                    running = False
                elif k == pygame.K_SPACE:
                    game.running = not game.running
                elif k == pygame.K_n:
                    game.step_once()
                elif k == pygame.K_c:
                    game.clear()
                elif k == pygame.K_r:
                    game.soup()
                elif k == pygame.K_g:
                    game.show_grid = not game.show_grid
                elif k == pygame.K_a:
                    game.show_age = not game.show_age
                elif k in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    game.speed_idx = min(game.speed_idx + 1, len(SPEEDS) - 1)
                elif k in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    game.speed_idx = max(game.speed_idx - 1, 0)
                elif k in key_to_pattern:
                    x, y = to_cell(pygame.mouse.get_pos())
                    if 0 <= x < cols and 0 <= y < rows:
                        game.stamp(key_to_pattern[k], x, y)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                brush = event.button == 1
                last_cell = to_cell(event.pos)
                game.paint_line(last_cell, last_cell, brush)
            elif event.type == pygame.MOUSEBUTTONUP and event.button in (1, 3):
                brush, last_cell = None, None
            elif event.type == pygame.MOUSEMOTION and brush is not None:
                here = to_cell(event.pos)
                game.paint_line(last_cell, here, brush)
                last_cell = here

        # ---- simulation: fixed generations/second independent of frame rate ----
        if game.running:
            accumulator += dt * game.speed
            steps = 0
            while accumulator >= 1.0 and steps < MAX_STEPS_PER_FRAME:
                game.step_once()
                accumulator -= 1.0
                steps += 1
            accumulator = min(accumulator, 1.0)   # drop backlog if we fell behind
        else:
            accumulator = 0.0

        # ---- drawing ----
        screen.fill(BG)
        inner = max(1, cell - 1) if game.show_grid and cell > 3 else cell
        for y, row in enumerate(game.grid):
            for x, alive in enumerate(row):
                if alive:
                    if game.show_age:
                        t = min(game.ages[y][x] - 1, AGE_SPAN) / AGE_SPAN
                        color = lerp(NEWBORN, OLD, t)
                    else:
                        color = PLAIN
                    screen.fill(color, (ox + x * cell, oy + y * cell, inner, inner))
        if game.show_grid and cell > 3:
            for x in range(cols + 1):
                pygame.draw.line(screen, GRID_LINE, (ox + x * cell - 1, oy), (ox + x * cell - 1, oy + rows * cell))
            for y in range(rows + 1):
                pygame.draw.line(screen, GRID_LINE, (ox, oy + y * cell - 1), (ox + cols * cell, oy + y * cell - 1))
            # Lines sit in the 1px gap each live cell leaves, so they never cover cells.

        # HUD (translucent panel, top-left)
        lines = [
            f"Generation: {game.generation}",
            f"Population: {game.population}",
            f"Speed: {game.speed} gen/s",
            f"Pattern: {game.pattern_name}",
            "State: " + ("RUNNING" if game.running else "PAUSED"),
        ]
        panel = pygame.Surface((230, 20 * len(lines) + 10), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        screen.blit(panel, (6, 6))
        for i, text in enumerate(lines):
            screen.blit(font.render(text, True, (220, 230, 240)), (12, 11 + i * 20))
        screen.blit(font.render(hint, True, (120, 130, 150)), (8, height - 22))

        pygame.display.flip()

    pygame.quit()
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Conway's Game of Life")
    p.add_argument("--headless", action="store_true", help="run without a window")
    p.add_argument("--ticks", type=int, default=100, help="generations to run (headless)")
    p.add_argument("--seed", type=int, default=None, help="random seed")
    p.add_argument("--cols", type=int, default=DEFAULT_COLS)
    p.add_argument("--rows", type=int, default=DEFAULT_ROWS)
    p.add_argument("--width", type=int, default=DEFAULT_WINDOW[0])
    p.add_argument("--height", type=int, default=DEFAULT_WINDOW[1])
    a = p.parse_args()
    if a.headless:
        return run_headless(a.ticks, a.seed, a.cols, a.rows)
    return run_gui(a.cols, a.rows, (a.width, a.height), a.seed)


if __name__ == "__main__":
    sys.exit(main())

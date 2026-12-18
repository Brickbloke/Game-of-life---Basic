# Conway's Game of Life — Python + Pygame

## The rules

A live cell with 2 or 3 live neighbours survives.
A dead cell with exactly 3 live neighbours is born.
Everything else dies or stays dead.

## How the code files work together to make that happen

There are four code files. Each one does a single job, and the game is what happens when they run in order.

**`life.py` — the rules.** This is where the three lines above live as code. The grid is a list of rows of `0`s and `1`s. `step(grid)` builds a new grid: for every cell it counts its 8 neighbours (wrapping at the edges with `%`, so the world is a torus) and applies the rules in a single line:

```python
1 if n == 3 or (n == 2 and mid[x]) else 0
```

3 neighbours means alive — a dead cell is born, a live one survives. 2 neighbours means alive only if the cell already was. Anything else is dead. `step()` never changes the grid it was given; it returns a fresh one, so one generation is a clean, repeatable function of the last.

**`patterns.py` — the starting positions.** A pattern is just a list of `(x, y)` offsets — cells that start alive. It doesn't know the rules at all; it only hands `life.py` a shape to begin from. A glider is five offsets, the Gosper gun is a few dozen. Same rules, different starting shape, completely different story.

**`main.py` — the loop that runs the rules.** It owns the window and the `Game` object (the grid, the generation number, the population). Every frame it asks `life.step()` for the next generation and draws the result: live cells as bright squares, dead ones as empty dark grid. Mouse input just flips cells in the grid between steps; pressing `1`–`7` stamps a pattern from `patterns.py` onto the grid. The simulation, the drawing, and the input are separate — `main.py` never implements a rule itself, it only calls `life.step()` over and over and shows what comes back. That's why the thing on screen always matches the three lines above: there is only one place the rules exist, and everything else just feeds it and displays it.

**`test_life.py` — the proof.** It doesn't run the game; it calls `life.step()` directly and checks the results against the rules by hand: a glider moves one cell diagonally after 4 steps, a blinker flips back after 2, a pulsar repeats after 3, the Gosper gun returns to its start shape plus one glider after 30, diehard is gone at 130. If any of those fail, the rules in `life.py` don't match the three lines — and the game would be wrong. They all pass.

**The whole flow, in one line:** a pattern (or your mouse) sets the starting cells → `main.py` calls `life.step()` once per generation → the new grid is drawn → `test_life.py` proves each step followed the rules.

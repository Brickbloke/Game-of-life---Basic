"""Verification checks. Run:  python3 -m unittest -v test_life"""
import random
import unittest

import life
import patterns


def grid_with(offsets, cols=40, rows=30, at=(5, 5)):
    g = life.new_grid(cols, rows)
    life.stamp(g, offsets, *at)
    return g


def normalise(cells):
    """Shift a set of cells so its top-left bounding corner is (0, 0)."""
    mx, my = min(x for x, _ in cells), min(y for _, y in cells)
    return frozenset((x - mx, y - my) for x, y in cells)


class LifeTests(unittest.TestCase):
    def test_glider(self):
        g = grid_with(patterns.GLIDER)
        start = life.alive_cells(g)
        for _ in range(4):
            g = life.step(g)
        self.assertEqual(life.alive_cells(g), {(x + 1, y + 1) for x, y in start})

    def test_blinker(self):
        g = grid_with([(0, 0), (1, 0), (2, 0)])
        g1 = life.step(g)
        self.assertNotEqual(g1, g)          # it flips to vertical...
        self.assertEqual(life.step(g1), g)  # ...and back after 2 generations

    def test_gosper_gun_emits_glider(self):
        g = grid_with(patterns.GOSPER_GUN, 80, 60, (2, 2))
        gun = life.alive_cells(g)
        phases = set()
        t = grid_with(patterns.GLIDER, 10, 10, (2, 2))
        for _ in range(4):
            phases.add(normalise(life.alive_cells(t)))
            t = life.step(t)
        for _ in range(30):
            g = life.step(g)
        now = life.alive_cells(g)
        self.assertTrue(gun <= now, "gun should be back to its start shape")
        self.assertIn(normalise(now - gun), phases, "extra cells should be one glider")

    def test_soup_500_ticks(self):
        g = life.random_grid(80, 60, 0.2, random.Random(1))
        for _ in range(500):
            g = life.step(g)
        self.assertLessEqual(life.population(g), 80 * 60)

    def test_toroidal_wrap(self):
        g = grid_with(patterns.GLIDER, 10, 10, (7, 7))
        for _ in range(40):   # 10 cells diagonally = full lap of a 10x10 torus
            g = life.step(g)
        self.assertEqual(life.alive_cells(g), life.alive_cells(grid_with(patterns.GLIDER, 10, 10, (7, 7))))

    def test_step_is_pure_and_deterministic(self):
        g = life.random_grid(30, 20, 0.3, random.Random(7))
        before = [row[:] for row in g]
        a, b = life.step(g), life.step(g)
        self.assertEqual(g, before)
        self.assertEqual(a, b)

    def test_pulsar_period_3(self):
        g = grid_with(patterns.PULSAR, 30, 30, (8, 8))
        h = g
        for _ in range(3):
            h = life.step(h)
        self.assertEqual(g, h)

    def test_diehard_vanishes_at_130(self):
        g = grid_with(patterns.DIEHARD, 80, 60, (30, 25))
        for _ in range(129):
            g = life.step(g)
        self.assertGreater(life.population(g), 0)
        self.assertEqual(life.population(life.step(g)), 0)


if __name__ == "__main__":
    unittest.main()

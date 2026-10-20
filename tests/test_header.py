"""Tests for the profile banner generator."""

import random
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from header import config as C
from header.contributions import cell_at, load, simulate
from header.eater import eat_path, eat_times, step_times
from header.glyphs import glyphs, letter_centers
from header import timeline as T
from header.render import build


class TimelineTests(unittest.TestCase):
    def test_order(self):
        self.assertLess(T.type1_end(), T.delete_start())
        self.assertLess(T.delete_start(), T.type2_start())
        self.assertLess(T.type2_end(), T.convert_start())
        self.assertLess(T.convert_end(), T.eat_start())
        self.assertLess(T.eat_start() - T.convert_end(), 0.2)
        self.assertLess(T.eat_start(), T.total_s(10))


class GlyphTests(unittest.TestCase):
    def test_count(self):
        g = glyphs()
        self.assertEqual(len(g), T.n_letters())
        self.assertEqual(g[0]["ch"], "h")
        self.assertEqual(g[-1]["ch"], "o")


class ContributionTests(unittest.TestCase):
    def test_seed_is_deterministic(self):
        a = simulate(random.Random(1))
        b = simulate(random.Random(1))
        self.assertEqual(a, b)

    def test_different_seeds_differ(self):
        a = simulate(random.Random(1))
        b = simulate(random.Random(2))
        self.assertNotEqual(set(a), set(b))

    def test_skips_missing_last_week_cells(self):
        fills = simulate(random.Random(1))
        for c, r in fills:
            self.assertTrue(C.cell_exists(c, r))

    def test_spread_stays_in_letter_column_band(self):
        fills = simulate(random.Random(5))
        cols = [cell_at(x, y)[0] for x, y in letter_centers()]
        first = cols[0]
        last = cols[-1]
        self.assertGreater(last - first, 10)
        for c, r in fills:
            nearest = min(abs(c - lc) for lc in cols)
            self.assertLessEqual(nearest, 2)

    def test_github_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            load("github", random.Random(0))

    def test_unknown_source(self):
        with self.assertRaises(ValueError):
            load("nope", random.Random(0))


class EaterTests(unittest.TestCase):
    def test_enters_from_bottom_of_leftover_week(self):
        cells = [(10, 2), (40, 1), (C.COLS - 1, 0)]
        path = eat_path(cells, random.Random(0))
        self.assertEqual(path[0], (C.COLS - 1, C.LAST_WEEK_DAYS))
        self.assertEqual(path[1], (C.COLS - 1, C.LAST_WEEK_DAYS - 1))

    def test_steps_are_orthogonal(self):
        fills = simulate(random.Random(3))
        path = eat_path(list(fills), random.Random(3))
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)

    def test_escapes_the_grid(self):
        fills = simulate(random.Random(3))
        path = eat_path(list(fills), random.Random(3))
        rim = [p for p in path if p[1] < 0 or p[1] >= C.ROWS]
        self.assertTrue(rim)

    def test_visits_every_filled_cell(self):
        cells = [(0, 0), (3, 1), (1, 2), (8, 4)]
        path = eat_path(cells, random.Random(1))
        self.assertTrue(set(cells).issubset(set(path)))

    def test_path_changes_with_seed(self):
        cells = [(i, i % 7) for i in range(0, 40, 3)]
        a = eat_path(cells, random.Random(1))
        b = eat_path(cells, random.Random(2))
        self.assertNotEqual(a, b)
        self.assertTrue(set(cells).issubset(set(a)))
        self.assertTrue(set(cells).issubset(set(b)))

    def test_eat_steps_speed_up_as_it_fades(self):
        fills = simulate(random.Random(3))
        path = eat_path(list(fills), random.Random(3))
        times = step_times(path, random.Random(3))
        self.assertEqual(len(times), len(path))
        dts = [b - a for a, b in zip(times, times[1:])]
        self.assertTrue(dts)
        self.assertGreater(dts[0], dts[-1])
        self.assertAlmostEqual(dts[0], C.EAT_STEP, delta=0.02)
        self.assertLess(dts[-1], C.EAT_STEP * 0.7)

    def test_eat_times_cover_fills(self):
        fills = [(0, 0), (2, 0), (4, 1)]
        rng = random.Random(0)
        path = eat_path(fills, rng)
        times = step_times(path, random.Random(0))
        eaten = eat_times(path, fills, times)
        self.assertEqual(len(eaten), 3)


class RenderTests(unittest.TestCase):
    def test_svg_has_snk_snake_and_partial_last_week(self):
        svg = build(rng=random.Random(7))
        self.assertIn("@keyframes L0", svg)
        self.assertIn("@keyframes s0", svg)
        self.assertIn('id="snake"', svg)
        self.assertIn("var(--ce)", svg)
        self.assertIn("prefers-color-scheme: dark", svg)
        self.assertNotIn('rx="8"', svg)
        self.assertIn('width="14.4"', svg)
        self.assertIn('fill="%s"' % C.SNAKE, svg)
        self.assertTrue(svg.startswith("<svg"))
        self.assertGreaterEqual(svg.count("<rect"), 50)
        self.assertIn('height="%d"' % C.H, svg)

    def test_halo_snake_head_fits_in_canvas(self):
        head = C.SNAKE_PARTS[0][1]
        off = (C.SIZE - head) / 2.0
        for c, r in ((0, -1), (0, C.ROWS), (C.COLS - 1, -1), (C.COLS - 1, C.ROWS)):
            x = C.OX + c * C.PITCH + off
            y = C.OY + r * C.PITCH + off
            self.assertGreaterEqual(y, 0, msg="top clip at %s" % ((c, r),))
            self.assertLessEqual(y + head, C.H, msg="bottom clip at %s" % ((c, r),))
            self.assertGreaterEqual(x, -0.05)
            self.assertLessEqual(x + head, C.W + 0.05)


if __name__ == "__main__":
    unittest.main()

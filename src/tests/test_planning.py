"""Testes dos caminhos sem depender de ROS nem de simulador."""
import random
import unittest

from nav_autonoma.planning import astar, bfs


class PlanningTests(unittest.TestCase):
    def assert_valid_path(self, grid, path, start, goal):
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)
        for x, y in path:
            self.assertEqual(grid[y][x], 0)
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            self.assertEqual(abs(x2 - x1) + abs(y2 - y1), 1)

    def test_detour_and_optimal_cost(self):
        grid = [[0, 1, 0], [0, 1, 0], [0, 0, 0]]
        for search in (bfs, astar):
            with self.subTest(search=search.__name__):
                path = search(grid, (0, 0), (2, 0))
                self.assert_valid_path(grid, path, (0, 0), (2, 0))
                self.assertEqual(len(path) - 1, 6)

    def test_start_is_goal_and_no_path(self):
        for search in (bfs, astar):
            self.assertEqual(search([[0]], (0, 0), (0, 0)), [(0, 0)])
            self.assertIsNone(search([[0, 1, 0]], (0, 0), (2, 0)))

    def test_invalid_inputs(self):
        cases = [([], (0, 0), (0, 0)), ([[0], [0, 0]], (0, 0), (0, 0)),
                 ([[0, 2]], (0, 0), (1, 0)), ([[0, 1]], (0, 0), (1, 0)),
                 ([[0]], (-1, 0), (0, 0)), ([[0]], (0.0, 0), (0, 0))]
        for search in (bfs, astar):
            for grid, start, goal in cases:
                with self.subTest(search=search.__name__, grid=grid, start=start, goal=goal):
                    with self.assertRaises(ValueError):
                        search(grid, start, goal)

    def test_astar_matches_bfs_on_seeded_grids(self):
        rng = random.Random(42)
        for _ in range(100):
            grid = [[int(rng.random() < 0.3) for _ in range(8)] for _ in range(6)]
            start, goal = (0, 0), (7, 5)
            grid[0][0] = grid[5][7] = 0
            reference, actual = bfs(grid, start, goal), astar(grid, start, goal)
            if reference is None:
                self.assertIsNone(actual)
            else:
                self.assertIsNotNone(actual)
                self.assert_valid_path(grid, actual, start, goal)
                self.assertEqual(len(actual), len(reference))


if __name__ == "__main__":
    unittest.main()

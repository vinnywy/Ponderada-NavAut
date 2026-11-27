import unittest

from nav_autonoma.exploration import Explorer, OFFSETS


def sensors(grid, pos):
    return {name: grid.get((pos[0] + dr, pos[1] + dc), "b")
            for name, (dr, dc) in OFFSETS.items()}


class ExplorationTests(unittest.TestCase):
    def test_explores_branches_backtracks_and_does_not_enter_target(self):
        grid = {(0, 0): "f", (0, 1): "f", (0, 2): "t",
                (1, 0): "f", (2, 0): "f", (2, 1): "f"}
        explorer = Explorer()
        moves = []
        while True:
            explorer.observe(sensors(grid, explorer.position))
            direction = explorer.next_move()
            if direction is None:
                break
            moves.append(direction)
            explorer.apply_move(direction, True)
            self.assertNotEqual(explorer.position, (0, 2))
            self.assertLess(len(moves), 30)
        self.assertEqual(explorer.visited, {p for p, v in grid.items() if v == "f"})
        self.assertEqual(explorer.target, (0, 2))
        self.assertEqual(explorer.cells[(0, 2)], "t")
        self.assertEqual(explorer.position, (0, 0))
        self.assertEqual(len(moves), 2 * (len(explorer.visited) - 1))

    def test_diagonal_target_observed_but_not_entered(self):
        explorer = Explorer()
        explorer.observe(sensors({(1, 1): "t"}, (0, 0)))
        self.assertEqual(explorer.target, (1, 1))
        self.assertIsNone(explorer.next_move())

    def test_failed_move_does_not_change_position(self):
        explorer = Explorer()
        explorer.observe(sensors({(0, 1): "f"}, (0, 0)))
        direction = explorer.next_move()
        with self.assertRaises(RuntimeError):
            explorer.apply_move(direction, False)
        self.assertEqual(explorer.position, (0, 0))

    def test_missing_sensor_rejected(self):
        with self.assertRaises(ValueError):
            Explorer().observe({"up": "f"})


if __name__ == "__main__":
    unittest.main()

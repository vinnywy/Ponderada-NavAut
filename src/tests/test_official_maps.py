"""Testa exploração e reprodução de rota nos mapas CSV do simulador."""
import csv
from pathlib import Path
import unittest

from nav_autonoma.exploration import Explorer, OFFSETS
from nav_autonoma.planning import astar, bfs

MAPS = Path(__file__).resolve().parents[1] / 'src' / 'cg' / 'maps'


def load_map(path):
    with path.open(newline='', encoding='utf-8') as file:
        return list(csv.reader(file))


def find(grid, value):
    positions = [(row, col) for row, line in enumerate(grid)
                 for col, cell in enumerate(line) if cell == value]
    if len(positions) != 1:
        raise ValueError(f'{value}: esperada uma célula, encontradas {len(positions)}')
    return positions[0]


class OfficialMapsTests(unittest.TestCase):
    def test_reproduces_exact_astar_route(self):
        paths = sorted(MAPS.glob('*.csv'))
        self.assertTrue(paths, 'Nenhum mapa oficial encontrado')
        for map_path in paths:
            with self.subTest(map=map_path.name):
                grid = load_map(map_path)
                start = find(grid, 'r')
                target = find(grid, 't')
                explorer = Explorer()
                moves = 0
                while True:
                    row = explorer.position[0] + start[0]
                    col = explorer.position[1] + start[1]
                    sensors = {}
                    for name, (dr, dc) in OFFSETS.items():
                        r, c = row + dr, col + dc
                        sensors[name] = (grid[r][c] if 0 <= r < len(grid)
                                         and 0 <= c < len(grid[r]) else 'b')
                    explorer.observe(sensors)
                    direction = explorer.next_move()
                    if direction is None:
                        break
                    explorer.apply_move(direction, True)
                    moves += 1
                    self.assertLessEqual(moves, 2 * len(grid) * len(grid[0]))
                self.assertEqual(explorer.target, (target[0] - start[0], target[1] - start[1]))
                minrow = min(row for row, _ in explorer.cells)
                maxrow = max(row for row, _ in explorer.cells)
                mincol = min(col for _, col in explorer.cells)
                maxcol = max(col for _, col in explorer.cells)
                partial = [[0 if explorer.cells.get((r, c)) in ('f', 't') else 1
                            for c in range(mincol, maxcol + 1)]
                           for r in range(minrow, maxrow + 1)]
                pstart = (-mincol, -minrow)
                pgoal = (explorer.target[1] - mincol, explorer.target[0] - minrow)
                reconstructed = astar(partial, pstart, pgoal)
                complete = [[int(cell == 'b') for cell in line] for line in grid]
                origin = (start[1], start[0])
                goal = (target[1], target[0])
                expected = astar(complete, origin, goal)
                self.assertIsNotNone(expected)
                self.assertEqual(len(expected), len(bfs(complete, origin, goal)))
                self.assertIsNotNone(reconstructed)
                absolute = [(x + mincol + start[1], y + minrow + start[0])
                            for x, y in reconstructed]
                self.assertEqual(absolute, expected)

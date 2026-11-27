"""Busca de caminhos em uma grade de quatro direções com custo unitário.

A grade é indexada como grid[y][x], com 0 para livre e 1 para bloqueado.
Os caminhos incluem tanto a origem como o destino; None indica ausência de rota.
"""

from collections import deque
from heapq import heappop, heappush
from itertools import count


def _validate(grid, start, goal):
    """Rejeita entradas malformadas antes de iniciar a busca."""
    if not grid or not grid[0]:
        raise ValueError("A grade deve ter pelo menos uma linha e uma coluna")
    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("A grade deve ser retangular")
    if any(cell not in (0, 1) for row in grid for cell in row):
        raise ValueError("Cada célula deve ser 0 (livre) ou 1 (bloqueada)")
    for point in (start, goal):
        if (not isinstance(point, tuple) or len(point) != 2
                or any(type(value) is not int for value in point)):
            raise ValueError("Coordenadas devem ser tuplas (x, y) de inteiros")
        x, y = point
        if not (0 <= y < len(grid) and 0 <= x < width):
            raise ValueError("Coordenada fora da grade")
        if grid[y][x] != 0:
            raise ValueError("Origem e destino devem estar livres")


def _neighbors(grid, point):
    x, y = point
    # Ordem fixa torna reproduzíveis as escolhas entre caminhos de mesmo custo.
    for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        nx, ny = x + dx, y + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]) and grid[ny][nx] == 0:
            yield nx, ny


def _path(parents, goal):
    route = []
    point = goal
    while point is not None:
        route.append(point)
        point = parents[point]
    return list(reversed(route))


def bfs(grid, start, goal):
    """Busca em largura: encontra uma rota mínima em número de movimentos."""
    _validate(grid, start, goal)
    queue = deque([start])
    parents = {start: None}
    while queue:
        point = queue.popleft()
        if point == goal:
            return _path(parents, goal)
        for neighbor in _neighbors(grid, point):
            if neighbor not in parents:
                parents[neighbor] = point
                queue.append(neighbor)
    return None


def astar(grid, start, goal):
    """A* com distância Manhattan, admissível para quatro direções e custo 1."""
    _validate(grid, start, goal)
    sequence = count()
    frontier = [(0, next(sequence), 0, start)]
    parents = {start: None}
    costs = {start: 0}
    while frontier:
        _, _, cost, point = heappop(frontier)
        # Ignora entrada antiga caso uma rota mais barata tenha sido descoberta.
        if cost != costs[point]:
            continue
        if point == goal:
            return _path(parents, goal)
        for neighbor in _neighbors(grid, point):
            new_cost = cost + 1
            if new_cost < costs.get(neighbor, float("inf")):
                costs[neighbor] = new_cost
                parents[neighbor] = point
                heuristic = abs(neighbor[0] - goal[0]) + abs(neighbor[1] - goal[1])
                heappush(frontier, (new_cost + heuristic, next(sequence), new_cost, neighbor))
    return None

"""Interface ROS entre os algoritmos de navegação e o simulador da aula."""
import json
import os
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from cg_interfaces.msg import RobotSensors
from cg_interfaces.srv import GetMap, MoveCmd

from .planning import astar
from .exploration import Explorer

DIRECTIONS = {(0, -1): 'up', (0, 1): 'down', (-1, 0): 'left', (1, 0): 'right'}
SENSOR_NAMES = ('up', 'down', 'left', 'right', 'up_left', 'up_right', 'down_left', 'down_right')


class MazeClient(Node):
    """Cliente de serviços e assinante dos sensores do simulador."""

    def __init__(self):
        super().__init__('navegacao_autonoma')
        self.move_delay = float(os.environ.get('NAV_DELAY', '0'))
        if self.move_delay < 0:
            raise ValueError('NAV_DELAY deve ser um número não negativo.')
        self.move_client = self.create_client(MoveCmd, '/move_command')
        self.map_client = self.create_client(GetMap, '/get_map')
        qos = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.sensor = None
        self.sensor_count = 0
        self.create_subscription(RobotSensors, '/culling_games/robot_sensors', self._sensor_callback, qos)

    def _sensor_callback(self, message):
        self.sensor = {name: getattr(message, name) for name in SENSOR_NAMES}
        self.sensor_count += 1

    def call(self, client, request, timeout=10.0):
        if not client.wait_for_service(timeout_sec=timeout):
            raise RuntimeError('Serviço indisponível; inicie o simulador primeiro.')
        future = client.call_async(request)
        rclpy.spin_until_future_complete(self, future, timeout_sec=timeout)
        if not future.done() or future.exception() is not None:
            raise RuntimeError('A chamada ao serviço falhou ou expirou.')
        return future.result()

    def move(self, direction):
        request = MoveCmd.Request()
        request.direction = direction
        response = self.call(self.move_client, request)
        # Uma pausa opcional permite observar cada passo na janela do jogo.
        if self.move_delay:
            time.sleep(self.move_delay)
        return response

    def read_sensor(self):
        # O tipo RobotSensors não tem timestamp. Descartamos a primeira amostra
        # recebida e esperamos outra; isso reduz, mas não elimina, o risco de atraso.
        initial = self.sensor_count
        deadline = time.monotonic() + 5.0
        while self.sensor_count < initial + 2 and time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.2)
        if self.sensor_count < initial + 2:
            raise RuntimeError('Nenhuma mensagem atual de sensor recebida.')
        return self.sensor

    def run_path(self, path):
        for current, following in zip(path, path[1:]):
            delta = (following[0] - current[0], following[1] - current[1])
            response = self.move(DIRECTIONS[delta])
            if not response.success:
                raise RuntimeError(f'Movimento recusado: {current} → {following}.')
        self.get_logger().info(f'Alvo alcançado: {len(path) - 1} movimentos.')

    def known_map(self):
        response = self.call(self.map_client, GetMap.Request())
        rows, cols = response.occupancy_grid_shape
        cells = list(response.occupancy_grid_flattened)
        if rows * cols != len(cells):
            raise RuntimeError('Dimensões do mapa incompatíveis com os dados recebidos.')
        grid = [[0 if cells[y * cols + x] in ('f', 'r', 't') else 1
                 for x in range(cols)] for y in range(rows)]
        starts = [(i % cols, i // cols) for i, cell in enumerate(cells) if cell == 'r']
        goals = [(i % cols, i // cols) for i, cell in enumerate(cells) if cell == 't']
        if len(starts) != 1 or len(goals) != 1:
            raise RuntimeError('O mapa deve conter um robô e um alvo.')
        path = astar(grid, starts[0], goals[0])
        if path is None:
            raise RuntimeError('Não existe rota até o alvo neste mapa.')
        with open('rota_parte1.json', 'w', encoding='utf-8') as output:
            json.dump({'inicio': starts[0], 'alvo': goals[0], 'rota': path,
                       'custo_movimentos': len(path) - 1}, output, indent=2)
        self.get_logger().info('Rota salva em rota_parte1.json.')
        self.run_path(path)

    def explore(self):
        explorer = Explorer()
        while True:
            explorer.observe(self.read_sensor())
            direction = explorer.next_move()
            if direction is None:
                break
            response = self.move(direction)
            explorer.apply_move(direction, response.success)
            if not response.success:
                raise RuntimeError('Movimento recusado durante a exploração.')
        if explorer.target is None:
            raise RuntimeError('Exploração encerrada sem encontrar o alvo.')
        # A origem é arbitrária na parte 2. Células não observadas permanecem
        # bloqueadas no planejamento, sem consultar o serviço de mapa completo.
        rows = [p[0] for p in explorer.cells]
        cols = [p[1] for p in explorer.cells]
        min_row, max_row, min_col, max_col = min(rows), max(rows), min(cols), max(cols)
        grid = [[0 if explorer.cells.get((y, x)) in ('f', 't') else 1
                 for x in range(min_col, max_col + 1)]
                for y in range(min_row, max_row + 1)]
        xy = lambda p: (p[1] - min_col, p[0] - min_row)
        path = astar(grid, xy(explorer.start), xy(explorer.target))
        if path is None:
            raise RuntimeError('O mapa observado não contém rota entre início e alvo.')
        with open('mapa_explorado.json', 'w', encoding='utf-8') as output:
            json.dump({'origem_linha_coluna': [min_row, min_col], 'grade_planejamento': grid,
                       'estados': [[explorer.cells.get((y, x), '?')
                                    for x in range(min_col, max_col + 1)]
                                   for y in range(min_row, max_row + 1)],
                       'legenda': {'f': 'livre', 'b': 'ocupado',
                                   't': 'alvo', '?': 'desconhecido'},
                       'custo_movimentos': len(path) - 1, 'inicio': xy(explorer.start), 'alvo': xy(explorer.target),
                       'rota': path}, output, ensure_ascii=False, indent=2)
        self.get_logger().info(f'Mapa salvo em mapa_explorado.json; rota: {len(path) - 1} movimentos.')
        # O retorno da DFS termina na posição inicial, permitindo reproduzir
        # a rota diretamente, sem depender do reset assíncrono do simulador.
        if explorer.position != explorer.start:
            raise RuntimeError('A exploração não terminou na posição inicial.')
        self.run_path(path)


def run(mode):
    rclpy.init()
    node = MazeClient()
    try:
        getattr(node, mode)()
    except (RuntimeError, ValueError) as error:
        node.get_logger().error(str(error))
        raise SystemExit(1) from error
    finally:
        node.destroy_node()
        rclpy.shutdown()


def parte1():
    run('known_map')


def parte2():
    run('explore')

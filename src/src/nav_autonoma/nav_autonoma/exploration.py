"""Exploração DFS com sensores locais, independente de ROS.

Coordenadas são relativas ao ponto inicial (linha, coluna). O alvo é observado,
mas nunca percorrido: no simulador, entrar nele encerra os movimentos.
"""

OFFSETS = {
    "up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1),
    "up_left": (-1, -1), "up_right": (-1, 1),
    "down_left": (1, -1), "down_right": (1, 1),
}
CARDINAL = ("up", "down", "left", "right")


def _neighbor(position, direction):
    dr, dc = OFFSETS[direction]
    return position[0] + dr, position[1] + dc


class Explorer:
    """Guarda observações e escolhe movimentos de DFS com retorno explícito."""

    def __init__(self, start=(0, 0)):
        self.start = tuple(start)
        self.position = self.start
        self.cells = {self.start: "f"}
        self.visited = {self.start}
        self.target = None
        self._stack = [self.start]
        self._pending = None

    def observe(self, sensors):
        """Registra os oito valores do sensor na posição atual."""
        if self._pending is not None:
            raise RuntimeError("Confirme o movimento antes de registrar sensores")
        if set(sensors) != set(OFFSETS):
            raise ValueError("São necessários os oito sensores")
        for direction, value in sensors.items():
            if value not in ("f", "b", "t", "r"):
                raise ValueError(f"Valor de sensor inválido: {value!r}")
            pos = _neighbor(self.position, direction)
            self.cells[pos] = "f" if value == "r" else value
            if value == "t":
                self.target = pos

    def next_move(self):
        """Retorna a próxima direção ou None ao terminar a área explorável."""
        if self._pending is not None:
            raise RuntimeError("Movimento anterior ainda não confirmado")
        for direction in CARDINAL:
            pos = _neighbor(self.position, direction)
            if self.cells.get(pos) == "f" and pos not in self.visited:
                self._pending = (direction, pos, False)
                return direction
        if len(self._stack) > 1:
            parent = self._stack[-2]
            for direction in CARDINAL:
                if _neighbor(self.position, direction) == parent:
                    self._pending = (direction, parent, True)
                    return direction
            raise RuntimeError("Pilha DFS inconsistente")
        return None

    def apply_move(self, direction, success):
        """Confirma a resposta do simulador antes de alterar a posição."""
        if self._pending is None or direction != self._pending[0]:
            raise ValueError("Movimento não corresponde ao solicitado")
        _, destination, backtracking = self._pending
        self._pending = None
        if not success:
            # Uma falha contradiz a leitura de célula livre; parar evita ciclos
            # e impede que a posição estimada diverja da posição real.
            raise RuntimeError(f"Movimento {direction} falhou; interrompendo exploração")
        self.position = destination
        if backtracking:
            self._stack.pop()
        else:
            self._stack.append(destination)
            self.visited.add(destination)

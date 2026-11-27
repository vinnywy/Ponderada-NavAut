#!/usr/bin/env python3
"""Compara movimentos, não coordenadas, pois a parte 2 usa origem relativa."""
import json
import sys
from pathlib import Path


def movimentos(rota):
    if not rota:
        raise ValueError('Rota vazia')
    resultado = []
    for atual, proxima in zip(rota, rota[1:]):
        delta = (proxima[0] - atual[0], proxima[1] - atual[1])
        if delta not in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            raise ValueError(f'Movimento inválido: {delta}')
        resultado.append(delta)
    return resultado


def main():
    if len(sys.argv) != 3:
        print('Uso: python3 scripts/comparar_rotas.py rota_parte1.json mapa_explorado.json', file=sys.stderr)
        return 2
    try:
        primeira, segunda = (json.loads(Path(nome).read_text(encoding='utf-8')) for nome in sys.argv[1:])
        a, b = movimentos(primeira['rota']), movimentos(segunda['rota'])
        if len(a) != primeira['custo_movimentos'] or len(b) != segunda['custo_movimentos']:
            raise ValueError('Custo salvo não corresponde à rota')
    except (OSError, KeyError, ValueError, TypeError, IndexError) as erro:
        print(f'Erro ao comparar: {erro}', file=sys.stderr)
        return 2
    if a != b:
        print(f'Rotas diferentes: parte 1 = {len(a)} movimentos; parte 2 = {len(b)}.')
        return 1
    print(f'Rotas idênticas: {len(a)} movimentos em cada parte.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

# Ponderada: navegação autônoma

Projeto de navegação em labirinto com ROS 2, Python e o simulador Pygame [Culling Games](https://github.com/rmnicola/culling_games). A entrega contempla planejamento com mapa conhecido e exploração para construir um mapa que reproduza a rota. O código do simulador e sua licença foram preservados no projeto; a documentação original está em [docs/SIMULADOR_ORIGINAL.md](docs/SIMULADOR_ORIGINAL.md).

- [Especificação, hipóteses e critérios de aceitação](docs/ESPECIFICACAO.md)
- [Preparação, execução e comparação das rotas](docs/EXECUCAO.md)
- [Ambiente e dependências](AMBIENTE.md)
- [Avaliação e evidências](docs/AVALIACAO.md)
- [Harness, skills e hook Git](HARNESS.md)

A parte 1 recebe a grade pelo serviço ROS `/get_map` e aplica A*. A parte 2 constrói sua própria grade a partir do tópico de sensores e percorre a área alcançável com DFS, sem entrar no alvo; depois volta ao ponto inicial e executa a rota calculada no mapa observado. O comparador confere a sequência das duas rotas, e os testes comparam o custo com BFS.

As duas partes geram `rota_parte1.json` e `mapa_explorado.json` no diretório corrente. Execute-as com o mesmo mapa e posição inicial. As limitações de sincronização de sensores e visualização gráfica estão na documentação de execução.

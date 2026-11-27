# Proposta para planejamento conjunto

## Objetivo e critério de otimização

Encontrar uma rota com o menor número de movimentos entre início e alvo em uma grade de quatro direções, com custo 1 por movimento. Paredes são bloqueadas. Esse critério é uma escolha explícita para tornar verificável a expressão “rota otimizada” do enunciado.

1. Parte 1: obter a grade pelo serviço `/get_map`, identificar início e alvo, executar A* com distância Manhattan e mover o robô com `/move_command`. Comparar o comprimento da rota com BFS, que é ótimo para custos unitários.
2. Parte 2: a partir de uma origem relativa conhecida, registrar células livres, bloqueadas e ainda desconhecidas pelos sensores em `/culling_games/robot_sensors`; explorar células alcançáveis com busca em profundidade e retorno. Não usar `/get_map` como entrada para o mapeamento. Preservar a localização do alvo ao detectá-lo. Como o simulador termina o jogo ao entrar no alvo, planejar a exploração sem entrar nele até que a informação necessária seja obtida. Retornar ao início durante a exploração, calcular a rota no mapa construído e reproduzi-la; o retorno evita depender do reset assíncrono do simulador.
3. Avaliação: testar rotas válidas, menor custo, situações sem rota e vários mapas; comparar os custos e observar a execução real no simulador. Rotas ótimas podem ter o mesmo comprimento e percursos diferentes; para afirmar reprodução literal, será necessário fixar a ordem de desempate e confirmar a mesma sequência.

A comunicação ROS é assíncrona: confirmar sucesso do movimento e usar uma leitura de sensor correspondente à nova posição antes de atualizar o mapa. Coordenadas e valores observados devem ser validados na integração.

A proposta ainda precisa de implementação e testes no simulador; não há garantia de que tudo funcionará sem ajustes. O escopo não exige SLAM físico, odometria real nem reconstrução 3D.

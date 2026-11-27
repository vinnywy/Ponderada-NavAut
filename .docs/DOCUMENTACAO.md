# Navegação autônoma em labirinto

A ponderada pede duas coisas. Primeiro, encontrar a menor rota com o mapa completo. Depois, explorar o labirinto e mostrar que o mapa construído permite reproduzir essa rota.

## Como a solução funciona

Cada célula livre é um vértice do grafo. As arestas ligam células vizinhas na horizontal e na vertical. Cada passo custa 1, então a menor rota é a que tem menos movimentos.

Na **parte 1**, o nó de navegação pede a grade completa ao serviço `/get_map`. O A* usa o custo já percorrido e a distância Manhattan até o alvo para escolher a próxima célula da busca. Manhattan soma as diferenças de linha e coluna. A estimativa funciona aqui porque cada passo altera só uma coordenada e as paredes só podem aumentar o caminho necessário. Com a rota pronta, o nó envia um comando por vez ao serviço `/move_command`.

Na **parte 2**, o nó não consulta o mapa completo. Ele começa em uma origem relativa e recebe as oito células vizinhas pelo tópico `/culling_games/robot_sensors`. A DFS visita uma passagem nova e volta pelo ramo anterior quando ele acaba. Uma célula desconhecida fica fora do planejamento até ser observada como livre.

A ideia de **odometria** aparece de forma simplificada. O nó parte de `(0, 0)` e soma um deslocamento de uma célula à linha ou à coluna após a confirmação de cada movimento. Assim, ele sabe onde registrar a próxima leitura dos sensores. Como as direções são fixas na grade, o código acompanha apenas a posição e dispensa medição de ângulo ou de giro das rodas.

O simulador encerra a partida quando o robô entra no alvo. Por isso, durante a DFS o nó registra o alvo quando o sensor o detecta e deixa a entrada para a rota final. Ao terminar a exploração, o robô está de volta à origem. O A* então calcula a menor rota no mapa observado. O comparador verifica os movimentos em ordem, já que os dois mapas usam origens diferentes.

A **DFS** guarda o ramo atual numa lista do Python usada como pilha. Ao avançar, `append()` coloca a nova posição no topo. Ao voltar, `pop()` remove a última posição, deixando o caminho de retorno disponível. No algoritmo **A\***, a fila de prioridade usa `heapq`, da biblioteca padrão do Python, para retirar a célula com o menor `g + h`. Nos testes, a **BFS** usa `collections.deque` e retira com `popleft()` a célula que entrou primeiro. Isso faz a busca avançar por camadas e permite conferir o menor número de passos. [Código da exploração](../src/src/nav_autonoma/nav_autonoma/exploration.py) e [código das buscas](../src/src/nav_autonoma/nav_autonoma/planning.py).

## O que desenvolvi e o que veio do simulador

Criei o pacote `nav_autonoma` e o nó `navegacao_autonoma` em Python com `rclpy`. O pacote oferece os executáveis `parte1` e `parte2`. Implementei o A* para planejar a rota, a DFS para explorar e montar a grade de ocupação, a BFS para conferir o custo nos testes e o comparador que verifica a sequência de movimentos das duas partes.

O Culling Games já publicava o tópico de sensores e oferecia os serviços abaixo. No meu nó, criei a assinatura do tópico e os clientes dos serviços de mapa e movimento. Nenhum tópico, serviço ou tipo de mensagem novo foi definido para esta solução.

| Interface | O que já vinha no Culling Games | O que implementei |
| --- | --- | --- |
| Tópico `/culling_games/robot_sensors` | O simulador publica mensagens `RobotSensors` com os oito vizinhos | Assinatura do tópico e leitura das mensagens para atualizar a grade da parte 2 |
| Serviço `/get_map` | O simulador responde com a grade completa e suas dimensões | Cliente que lê e reconstrói a grade para o A* da parte 1 |
| Serviço `/move_command` | O simulador aplica um passo e responde se o movimento foi aceito | Cliente que envia os passos nas duas partes e verifica a confirmação |
| Serviço `/reset` | O simulador oferece o reinício do labirinto | O nó de navegação não chama esse serviço. O retorno da DFS leva o robô de volta à origem |

Também ajustei o laço gráfico do simulador para rodar a até 60 quadros por segundo. Os formatos de mensagem e serviço continuam sendo os do pacote original `cg_interfaces`. [Código do nó de navegação](../src/src/nav_autonoma/nav_autonoma/ros_node.py) · [Repositório original do Culling Games](https://github.com/rmnicola/culling_games)

## Execução e testes

Rode os comandos na pasta `src/` do repositório. O `Containerfile` usa ROS 2 Jazzy e instala o Pygame.

```bash
podman build -t navegacao-ros:local -f Containerfile .
podman run --rm -v "$PWD:/workspace:Z" -w /workspace \
  localhost/navegacao-ros:local bash -lc 'source /opt/ros/jazzy/setup.bash && colcon build'
```

### Execução sem janela

Crie o contêiner com o vídeo do SDL desativado.

```bash
podman run -d --name nav-aula -v "$PWD:/workspace:Z" -w /workspace \
  -e SDL_VIDEODRIVER=dummy -e SDL_AUDIODRIVER=dummy \
  localhost/navegacao-ros:local sleep infinity
```

### Janela gráfica no Linux (X11/Xwayland)

Para ver o simulador, use este comando no lugar da criação do contêiner sem janela. A sessão gráfica precisa fornecer `DISPLAY` e um arquivo `XAUTHORITY` legível.

```bash
podman run -d --name nav-aula -v "$PWD:/workspace:Z" \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  -v "$XAUTHORITY:/tmp/nav-xauthority:ro" -w /workspace \
  -e DISPLAY="$DISPLAY" -e XAUTHORITY=/tmp/nav-xauthority \
  -e SDL_VIDEODRIVER=x11 -e SDL_AUDIODRIVER=dummy \
  localhost/navegacao-ros:local sleep infinity
```

### Rodar as duas partes

No primeiro terminal, abra o simulador com o mapa da demonstração.

```bash
podman exec -it nav-aula bash -lc \
  'source /opt/ros/jazzy/setup.bash && source install/setup.bash && ros2 run cg maze -- --map 1.csv'
```

Em outro terminal, execute a parte 1.

```bash
podman exec -e NAV_DELAY=0.12 nav-aula bash -lc \
  'source /opt/ros/jazzy/setup.bash && source install/setup.bash && ros2 run nav_autonoma parte1'
```

Quando terminar, encerre o simulador com Ctrl+C e abra novamente o mesmo mapa no primeiro terminal. Em seguida, rode a parte 2 e compare os arquivos gerados.

```bash
podman exec -e NAV_DELAY=0.04 nav-aula bash -lc \
  'source /opt/ros/jazzy/setup.bash && source install/setup.bash && ros2 run nav_autonoma parte2'
python3 scripts/comparar_rotas.py rota_parte1.json mapa_explorado.json
```

`NAV_DELAY` é opcional e indica a pausa em segundos após cada passo. Para encerrar o ambiente, pare o simulador e execute `podman stop nav-aula && podman rm nav-aula`.

Para testar os algoritmos sem iniciar o ROS 2, use o comando abaixo.

```bash
PYTHONPATH=src/nav_autonoma python3 -m unittest discover -s tests -v
```

## Avaliação e evidências

Os nove testes passaram. Eles cobrem casos de exploração, caminhos sem saída e os 11 mapas fornecidos, com sensores simulados a partir dos arquivos CSV. Nesses mapas, a rota no mapa completo e a rota no mapa observado tiveram a mesma sequência, e o custo coincidiu com o da BFS.

No simulador ROS 2, as duas partes chegaram ao alvo em `1.csv` e `2.csv`. Em cada mapa, o comparador confirmou a mesma sequência de 102 movimentos. Os passos da DFS são adicionais. Para repetir a comparação com os resultados salvos de `1.csv`, execute este comando na pasta `src/`.

```bash
python3 scripts/comparar_rotas.py ../.docs/evidencias/rota_parte1_mapa1.json ../.docs/evidencias/mapa_explorado_mapa1.json
```

Os resultados publicados dos dois mapas estão em `.docs/evidencias/`. Os arquivos JSON criados ao rodar o projeto ficam no workspace e são ignorados pelo Git.

O simulador foi limitado a 60 quadros por segundo depois que o loop gráfico sem limite apresentou timeouts no contêiner. As duas partes passaram após o ajuste. O tópico de sensores não informa o horário nem o número da amostra, por isso o nó espera novas mensagens após o movimento para reduzir a chance de usar uma leitura antiga.

## Capturas reais do simulador

### Parte 1 · Navegação com mapa conhecido

O robô azul percorre a rota até o alvo vermelho. Antes do primeiro movimento, o nó já tem a grade completa e a rota calculada.

![Janela do simulador durante a parte 1](assets/real-parte1.png)

### Parte 2 · Exploração e reprodução

À esquerda está a janela do simulador. À direita está o mapa construído com as leituras ROS da mesma execução. O cinza pontilhado indica o que o robô ainda desconhece. Quando ele volta ao início, a gravação pausa e aparece o trajeto em verde. Depois, o robô percorre essa rota até o alvo. As legendas e as pausas foram acrescentadas para facilitar a leitura do GIF.

![Exploração DFS, retorno ao início e execução da rota do A*](assets/real-parte2-mapa-lado-a-lado.gif)

## Como usei a IA

Um exemplo foi decidir quando o robô deveria entrar na célula do alvo.

1. **Planejamento.** Separei a exploração do cálculo da rota. A ideia era usar os sensores para descobrir o mapa e, com ele pronto, executar a menor rota.
2. **Debate.** Conversei com o assistente sobre parar no primeiro encontro com o alvo ou continuar explorando. Como entrar nessa célula encerra a partida e o primeiro caminho descoberto pode ser mais longo, escolhi registrar o alvo e voltar ao início antes da rota final.
3. **Implementação e validação.** Com apoio do assistente de código, implementei a exploração com DFS e usei A* para calcular a rota no mapa construído. Conferi a sequência de movimentos das duas partes no simulador e usei a BFS nos testes para verificar o custo.

A comparação me permitiu explicar por que a DFS percorre mais passos para aprender o mapa, enquanto o A* resolve o problema de encontrar a menor rota.

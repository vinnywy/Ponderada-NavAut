# Documentação do projeto de navegação autônoma

Este documento reúne a descrição da solução, preparação, execução, avaliação e referência do simulador. Os comandos são executados a partir de `src/`, salvo indicação diferente.

## Índice

- [Visão geral](#visão-geral)
- [Ambiente e dependências](#ambiente-e-dependências)
- [Especificação e critérios](#especificação-e-critérios)
- [Execução e testes](#execução-e-testes)
- [Avaliação e evidências](#avaliação-e-evidências)
- [Capturas reais do simulador](#capturas-reais-do-simulador)
- [Visualizações dos algoritmos](#visualizações-dos-algoritmos)
- [Simulador Culling Games](#simulador-culling-games)
- [Proposta inicial](#proposta-inicial)


## Visão geral

Projeto de navegação em labirinto com ROS 2, Python e o simulador Pygame [Culling Games](https://github.com/rmnicola/culling_games). A entrega contempla planejamento com mapa conhecido e exploração para construir um mapa que reproduza a rota. O código e a licença do simulador estão no projeto, junto com o [manual original do Culling Games](#simulador-culling-games). O laço gráfico recebeu um limite de 60 FPS para a demonstração.

- [Especificação, hipóteses e critérios de aceitação](#especificação-e-critérios)
- [Preparação, execução e comparação das rotas](#execução-e-testes)
- [Ambiente e dependências](#ambiente-e-dependências)
- [Avaliação e evidências](#avaliação-e-evidências)

A parte 1 recebe a grade pelo serviço ROS `/get_map` e aplica A*. A parte 2 constrói sua própria grade a partir do tópico de sensores e percorre a área alcançável com DFS, sem entrar no alvo; depois volta ao ponto inicial e executa a rota calculada no mapa observado. O comparador confere a sequência das duas rotas, e os testes comparam o custo com BFS.

As duas partes geram `rota_parte1.json` e `mapa_explorado.json` no diretório corrente. Execute-as com o mesmo mapa e posição inicial. As limitações de sincronização de sensores e visualização gráfica estão na documentação de execução.


## Ambiente e dependências

A pasta `src/` contém a solução e o simulador original, obtido de https://github.com/rmnicola/culling_games.

O ROS 2 Jazzy, colcon e Pygame foram preparados na imagem local `localhost/navegacao-ros:local` usando Podman. Eles estão dentro do contêiner, não instalados no sistema hospedeiro. Para reproduzir a imagem, execute dentro da pasta `src/` do repositório:

```bash
podman build -t navegacao-ros:local -f Containerfile .
podman run --rm -v "$PWD:/workspace:Z" -w /workspace localhost/navegacao-ros:local bash -lc 'source /opt/ros/jazzy/setup.bash && colcon build'
```

Para uma sessão dentro do contêiner:

```bash
podman run --rm -it -v "$PWD:/workspace:Z" -w /workspace localhost/navegacao-ros:local bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
```

O comando `ros2 run cg maze -- --map 1.csv` inicia o mesmo labirinto usado nas capturas. Para abrir a janela Pygame, siga a [configuração de acesso gráfico](#janela-gráfica-no-linux-x11xwayland). As duas partes foram verificadas no simulador, inclusive com janela no mapa `1.csv`.


Consulte [Execução e testes](#execução-e-testes) para rodar as duas partes e comparar os resultados. Os requisitos e as hipóteses estão em [Especificação e critérios](#especificação-e-critérios).


## Especificação e critérios

### Fontes e escopo

O PDF da ponderada (página 1) exige usar o simulador ROS do repositório Culling Games, achar uma rota otimizada com mapa conhecido e mapear durante a navegação, demonstrando que o mapa construído permite reproduzir a rota. A entrega é um repositório acessível. A aula 04 apresenta grade de ocupação, A*, Dijkstra e heurísticas; o README do simulador documenta `/get_map`, `/move_command`, `/reset` e o tópico de sensores. As aulas são referência de conceitos, não exigem implementar SLAM físico ou reconstrução 3D nesta atividade.

### Decisões e hipóteses

- Custo: um por movimento cardinal. Otimizada significa menor número de movimentos. O A* usa Manhattan e ordem de desempate determinística. Busca em largura (BFS) fornece referência independente para verificar o custo.
- O mapa conhecido vem de `/get_map` na parte 1. Na parte 2, a construção do mapa usa apenas sensores locais e movimentos confirmados, sem consultar `/get_map` nem arquivo de mapa. A posição inicial pode ser adotada como origem relativa; não precisamos conhecer coordenadas globais.
- As células observadas são livres, bloqueadas ou alvo; desconhecido não é tratado como livre. O sensor informa oito vizinhos, mas o robô se move apenas em quatro direções.
- Ao alcançar o alvo o jogo termina e ignora movimentos seguintes. Logo a exploração deve registrar o alvo sem entrar nele, explorar o espaço alcançável sem atravessá-lo e somente depois executar a rota. Qualquer rota simples até o alvo está inteiramente nesse espaço, salvo o último passo.
- Coordenadas de mapas construídos podem ser relativas; a comparação relevante é a sequência de movimentos ou o custo. Se houver rotas ótimas empatadas, ordenação determinística compartilhada permite comparar sequências.

### Critérios de aceitação

1. Um programa ROS carrega o mapa atual pelo serviço, encontra uma rota válida e mínima e a executa, confirmando o sucesso de cada movimento.
2. Outro programa constrói um mapa pela percepção durante exploração; não usa a grade completa nem a posição do alvo fornecida pelo serviço de movimento para planejar a exploração. Persiste o mapa, retorna ao ponto de partida pelo próprio percurso de exploração e executa a rota calculada a partir dele. Essa volta substitui o reset, cuja aplicação no simulador é assíncrona.
3. O caminho só atravessa células livres e termina no alvo; sem rota ou falha de serviço deve produzir erro claro, não sucesso falso.
4. Para o mesmo mapa e início, a rota baseada no mapa explorado reproduz a sequência da parte 1, com desempate igual; BFS confirma a otimalidade para custos unitários. São previstos testes em mapas com paredes, ciclos, alvo adjacente e ausência de rota.
5. O projeto documenta ambiente, execução e limitações; testes unitários cobrem algoritmos e é feita demonstração no simulador ROS real quando o ambiente permitir. Resultados são registrados separadamente de hipóteses e da compilação.

### Etapas

1. Especificar contratos e critérios (este documento).
2. Implementar e testar planejamento e exploração isoladamente.
3. Integrar serviços e tópico ROS 2, compilar e executar as duas partes no simulador.
4. Avaliar resultados e documentação, inclusive igualdade das rotas e comportamento em erros; registrar evidências reproduzíveis.


## Execução e testes

A partir da pasta `src/` deste repositório, construa a imagem e compile os pacotes:

```bash
podman build -t navegacao-ros:local -f Containerfile .
podman run --rm -v "$PWD:/workspace:Z" -w /workspace localhost/navegacao-ros:local bash -lc 'source /opt/ros/jazzy/setup.bash && colcon build'
```

Para verificar em modo sem janela, inicie um contêiner que permaneça aberto. Os comandos seguintes compartilham o mesmo ambiente ROS. `SDL_VIDEODRIVER=dummy` desativa a visualização gráfica.

```bash
podman run -d --name nav-aula -v "$PWD:/workspace:Z" -w /workspace \
  -e SDL_VIDEODRIVER=dummy -e SDL_AUDIODRIVER=dummy \
  localhost/navegacao-ros:local sleep infinity
```

Em um terminal, mantenha o simulador aberto:

```bash
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run cg maze -- --map 1.csv'
```

Em outro terminal, execute a parte 1:

```bash
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte1'
```

Encerre o simulador com Ctrl+C e inicie-o novamente com **o mesmo arquivo de mapa** e o mesmo comando anterior. Então execute:

```bash
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte2'
python3 scripts/comparar_rotas.py rota_parte1.json mapa_explorado.json
```

A parte 2 explora sem entrar no alvo, retorna ao início e percorre a rota calculada no mapa observado. O arquivo `mapa_explorado.json` distingue livre (`f`), bloqueado (`b`), alvo (`t`) e desconhecido (`?`). O comparador verifica a sequência de movimentos, sem confundir as coordenadas globais da parte 1 com as relativas da parte 2. Use os dois resultados do mesmo mapa e da mesma posição inicial: o comparador não autentica a origem dos arquivos.

Para encerrar o ambiente: `podman stop nav-aula` e `podman rm nav-aula`. Para rodar os testes de algoritmos sem ROS:

```bash
PYTHONPATH=src/nav_autonoma python3 -m unittest discover -s tests -v
```

A exibição da janela Pygame depende de configurar acesso gráfico do contêiner ao computador. O teste headless não verifica a janela. O tipo de mensagem do sensor não possui timestamp ou sequência: aguardar mensagens novas reduz o risco de usar uma leitura antiga, mas não é uma garantia formal de sincronização.

### Ajuste no simulador

O laço gráfico de `src/cg/cg/Game.py` foi limitado a 60 quadros por segundo
com `pygame.time.Clock().tick(60)`. Sem esse limite, observamos uso de uma CPU
inteira e interrupção de respostas do serviço de movimento no teste sem janela.
Após o ajuste, a parte 1 completou o mapa `1.csv` com 102 movimentos no ambiente
ROS 2 testado. O teste indica que o ajuste resolveu esse cenário, mas não prova
que toda falha de comunicação tenha a mesma causa.

### Janela gráfica no Linux (X11/Xwayland)

Se `DISPLAY` e `XAUTHORITY` estiverem configurados, inicie o contêiner com acesso ao socket e à credencial da sessão, sem desativar o controle de acesso do X11:

```bash
podman run -d --name nav-visual -v "$PWD:/workspace:Z" \
  -v /tmp/.X11-unix:/tmp/.X11-unix:ro \
  -v "$XAUTHORITY:/tmp/nav-xauthority:ro" -w /workspace \
  -e DISPLAY="$DISPLAY" -e XAUTHORITY=/tmp/nav-xauthority \
  -e SDL_VIDEODRIVER=x11 -e SDL_AUDIODRIVER=dummy \
  -e ROS_DOMAIN_ID=77 localhost/navegacao-ros:local sleep infinity
podman exec nav-visual bash -lc 'source /opt/ros/jazzy/setup.bash; colcon build'
```

Em um terminal, abra o simulador e mantenha-o aberto:

```bash
podman exec -it nav-visual bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run cg maze -- --map 1.csv'
```

Em outro terminal, execute a primeira parte com pausa de 0,12 segundo por movimento:

```bash
podman exec -e NAV_DELAY=0.12 nav-visual bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte1'
```

Reinicie o mesmo mapa após a conclusão e então rode a segunda parte:

```bash
podman exec nav-visual bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 service call /reset cg_interfaces/srv/Reset "{is_random: false}"'
podman exec -e NAV_DELAY=0.04 nav-visual bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte2'
python3 scripts/comparar_rotas.py rota_parte1.json mapa_explorado.json
```

`NAV_DELAY` é opcional e indica segundos de pausa após cada movimento; o padrão é zero. A exploração visita e retorna por corredores, portanto demora mais que a rota direta. Após o uso, `podman stop nav-visual && podman rm nav-visual` encerra e remove o contêiner. A receita foi testada nesta sessão Xwayland; outras configurações gráficas podem precisar de ajustes.


## Avaliação e evidências

Resultados observados neste ambiente de desenvolvimento:

| Critério | Evidência | Resultado |
| --- | --- | --- |
| Compilar pacotes ROS | `colcon build` no contêiner ROS 2 Jazzy | 4 pacotes compilados |
| Busca, falhas e exploração | `PYTHONPATH=src/nav_autonoma python3 -m unittest discover -s tests -v` | 9 testes passaram |
| Rota e custo em mapas fornecidos | Teste `test_official_maps`, que simula sensores dos 11 CSVs e compara sequência A* e custo BFS | Passou nos 11 mapas; teste de algoritmo, não execução ROS |
| Parte 1 no simulador | ROS 2 e Pygame em modo sem janela, mapa `1.csv` | Alvo alcançado em 102 movimentos |
| Parte 2 no simulador | Mesmo mapa e posição inicial | Mapa construído; alvo alcançado em 102 movimentos |
| Reprodução de rota | `python3 scripts/comparar_rotas.py docs/evidencias/rota_parte1_mapa1.json docs/evidencias/mapa_explorado_mapa1.json` | Sequências idênticas, 102 movimentos |
| Segundo mapa no simulador | Mesmo teste ROS headless em `2.csv`, com comparação das sequências | Ambas as partes chegaram ao alvo; sequências idênticas, 102 movimentos |
| Janela gráfica | Execução Xwayland com mapa `1.csv`, pausas entre movimentos e inspeção da janela durante a exploração e no final | Janela abriu; robô mudou de posição e tela de vitória apareceu. As duas execuções registraram 102 movimentos e sequência idêntica |

O simulador original possui laço de desenho sem limite de quadros. No contêiner ele ocupou um núcleo e serviços deixaram de responder após alguns movimentos. Limitar a 60 quadros por segundo foi seguido de conclusão bem-sucedida das duas partes; isso não prova uma causa única para o timeout. O teste não comprova robustez para qualquer condição de carga ou qualquer mapa. O sensor não fornece timestamp ou sequência, portanto a espera por mensagens reduz risco de amostra antiga sem eliminá-lo formalmente.

Na demonstração gráfica foi introduzida a variável opcional `NAV_DELAY` para tornar os passos visíveis. Depois da alteração, os nove testes de algoritmos passaram novamente.


## Capturas reais do simulador

As imagens e os GIFs desta seção foram capturados da janela Pygame do Culling Games durante uma execução com ROS 2 Jazzy e o mapa `1.csv`. O quadrado azul é o robô, o vermelho é o alvo e as células escuras são paredes. Os GIFs usam amostras da janela e aceleram a execução.

### Parte 1 · Navegação com mapa conhecido

O nó obteve a grade por `/get_map`, calculou a rota com A* e enviou cada movimento por `/move_command`. A captura mostra o robô percorrendo o caminho já calculado.

![Captura da janela durante a rota da parte 1](assets/real-parte1.png)

![GIF da execução da rota calculada na parte 1](assets/real-parte1.gif)

### Parte 2 · Exploração e reprodução

A execução começou no mesmo mapa e na mesma posição inicial. O nó leu os oito vizinhos pelo tópico de sensores e usou DFS para percorrer os ramos e voltar pelas passagens já observadas. A janela do simulador exibe o labirinto completo. O que o nó descobriu está registrado em `mapa_explorado.json` e ilustrado na seção seguinte. Após retornar ao início, o nó recalculou a rota com A* a partir do mapa observado e a executou.

![Captura da janela durante a exploração da parte 2](assets/real-parte2.png)

![Parte 2 lado a lado: janela do simulador e mapa observado durante DFS, pausa na origem, rota do A* e chegada](assets/real-parte2-mapa-lado-a-lado.gif)

À esquerda está a **captura da janela do simulador**. À direita, o **mapa observado pelo nó**, desenhado a partir das leituras ROS recebidas na mesma execução. As células cinza com um ponto continuam desconhecidas. O contador aumenta quando o nó registra uma célula pela primeira vez, incluindo paredes. Quando a DFS termina e o robô volta ao início, o traço verde mostra a rota que o A* calculou no mapa observado. A rota permanece visível enquanto o robô azul segue até o alvo. Durante esse percurso, o mapa fica fixo.

A gravação marca quatro momentos confirmados na execução. Durante a **DFS**, o robô explora e volta pelos corredores. A **pausa** começa quando o simulador confirma o retorno à célula inicial `(1, 1)`. A legenda **Execução da rota** entra antes do primeiro comando da rota calculada com o mapa explorado. Na **chegada**, o robô ocupa a célula do alvo `(14, 14)`, destacada no quadro final. Para a gravação, a janela mantém o tabuleiro visível na chegada. A pausa e as legendas são recursos da demonstração.

Versões anteriores: [somente a janela, com legendas](assets/real-parte2-legendada.gif) e [gravação original sem legendas](assets/real-parte2.gif).

As duas partes chegaram ao alvo. O comparador confirmou a mesma sequência de **102 movimentos** na rota final. Os deslocamentos da exploração são adicionais.

## Visualizações dos algoritmos

As imagens abaixo foram geradas com os algoritmos do projeto e o arquivo `1.csv`. **São visualizações geradas, não capturas da janela do simulador.** Para a exploração, as leituras de sensor foram simuladas a partir do CSV e os movimentos foram considerados bem-sucedidos; portanto, esta visualização não verifica a comunicação ROS ou a interface gráfica. O GIF mostra um quadro a cada 12 movimentos.

### Rota com mapa conhecido

O A* encontrou uma rota de 102 movimentos. A linha verde mostra as células da rota, o azul indica o início e o vermelho indica o alvo.

![Rota calculada pelo A* no mapa 1](assets/rota-astar.png)

O GIF a seguir foi gerado registrando as células retiradas da fila de prioridade do A* no arquivo `1.csv`. O azul-claro marca células já examinadas, o amarelo destaca a célula atual e o verde mostra a rota final. Cada quadro avança até cinco retiradas da fila. O simulador mostra os movimentos do robô, enquanto esta visualização mostra a busca que acontece em memória.

![Visualização gerada da ordem de busca do A* no mapa 1](assets/ordem-busca-astar.gif)

### Exploração e mapa observado

A animação mostra o estado observado pelo DFS durante 780 movimentos de exploração e retorno. As células cinzas ainda não foram observadas.

![Animação da exploração DFS no mapa 1](assets/exploracao-dfs.gif)

![Mapa observado ao final da exploração](assets/mapa-explorado.png)

## Simulador Culling Games

Este documento fornece um tutorial sobre como construir, executar e interagir
com o projeto Culling Games ROS 2.

### 1. Construindo o Workspace

Antes de executar qualquer parte do projeto, você precisa construir os pacotes.
Navegue até a raiz do workspace e execute:

```bash
colcon build
```

Este comando irá compilar todos os pacotes (`cg`, `cg_interfaces`, `cg_teleop`).
Lembre-se de "source" o workspace em qualquer novo terminal que você abrir:

```bash
source install/setup.bash
```

### 2. Executando o Jogo

O jogo principal é uma janela Pygame que exibe o labirinto e o movimento do
robô.

Para iniciar o jogo, execute o seguinte comando em um terminal:

```bash
ros2 run cg maze
```

#### Opções de Carregamento do Labirinto

Você pode especificar como o labirinto é carregado usando argumentos adicionais:

*   **Carregar um Labirinto Aleatório (Padrão):** Se nenhum argumento for fornecido, o jogo selecionará um labirinto aleatório do diretório `src/cg/maps`.
    ```bash
    ros2 run cg maze
    ```
*   **Carregar um Labirinto Específico:** Para carregar um labirinto pelo nome do arquivo (por exemplo, `test.csv`):
    ```bash
    ros2 run cg maze -- --map test.csv
    ```
*   **Gerar um Novo Labirinto:** Para gerar um novo labirinto aleatório e usá-lo imediatamente (esta opção tem precedência sobre `--map`):
    ```bash
    ros2 run cg maze -- --generate
    ```

### 3. Controlando o Robô

Existem duas maneiras de controlar o robô: usando o nó de teleoperação fornecido
ou enviando chamadas de serviço.

#### Método A: Usando o Nó de Teleoperação por Teclado

Esta é a maneira mais fácil de jogar.

1.  Em um **terminal separado** (enquanto o comando `ros2 run cg maze` ainda
    estiver em execução), inicie o nó de teleoperação:
    ```bash
    ros2 run cg_teleop teleop_keyboard
    ```
2.  O terminal exibirá as teclas de atalho. Use as seguintes teclas neste
    terminal para mover o robô na janela do jogo:
    *   **Cima:** `w`, `k`, ou a tecla Seta para Cima
    *   **Baixo:** `s`, `j`, ou a tecla Seta para Baixo
    *   **Esquerda:** `a`, `h`, ou a tecla Seta para Esquerda
    *   **Direita:** `d`, `l`, ou a tecla Seta para Direita

#### Método B: Enviando Chamadas de Serviço Manuais

Você também pode enviar comandos de movimento individuais usando o serviço
`/move_command`. Isso é útil para scripts ou depuração.

Para mover o robô um passo, use o comando `ros2 service call`. Por exemplo, para
mover para cima:

```bash
ros2 service call /move_command cg_interfaces/srv/MoveCmd "{direction: 'up'}"
```

Substitua `'up'` por `'down'`, `'left'` ou `'right'` para outras direções.

### 4. Sensoriamento do Ambiente

O robô publica continuamente seus arredores imediatos em um tópico. Isso simula
dados de sensores, mostrando o que está nas 8 células adjacentes (incluindo
diagonais).

*   **Tópico:** `/culling_games/robot_sensors`
*   **Tipo de Mensagem:** `cg_interfaces/msg/RobotSensors`

Para ver esses dados em tempo real, abra um novo terminal e execute:

```bash
ros2 topic echo /culling_games/robot_sensors
```

Você verá um fluxo de mensagens mostrando o que está nas células `up`, `down`,
`left`, `right`, `up_left`, etc., em relação ao robô.

### 5. Reiniciando o Jogo

O serviço `/reset` permite reiniciar o tabuleiro do jogo. Ele suporta dois
modos.

#### Reiniciando o Labirinto Atual

Se você quiser tentar o *mesmo* labirinto novamente desde o início.

*   **Com Teleoperação:** Pressione a tecla `r` no terminal `cg_teleop`.
*   **Comando Manual:**
    ```bash
    ros2 service call /reset cg_interfaces/srv/Reset "{is_random: false}"
    ```

#### Carregando um Novo Labirinto Aleatório

Se você quiser um novo desafio com um labirinto novo e selecionado
aleatoriamente.

*   **Com Teleoperação:** Pressione a tecla `n` no terminal `cg_teleop`.
*   **Comando Manual:**
    ```bash
    ros2 service call /reset cg_interfaces/srv/Reset "{is_random: true}"
    ```
A resposta do serviço informará o nome do arquivo do novo labirinto que foi
carregado.

### 6. Obtendo os Dados Completos do Labirinto

Se você quiser obter o layout de todo o labirinto atual (por exemplo, para
construir um mapa externo), você pode usar o serviço `/get_map`.

```bash
ros2 service call /get_map cg_interfaces/srv/GetMap
```

Isso retornará uma representação "achatada" da grade do labirinto e suas
dimensões.


## Proposta inicial

Este documento registra o planejamento inicial. Os resultados e as limitações observadas estão em [Avaliação e evidências](#avaliação-e-evidências).

### Objetivo e critério de otimização

Encontrar uma rota com o menor número de movimentos entre início e alvo em uma grade de quatro direções, com custo 1 por movimento. Paredes são bloqueadas. Esse critério é uma escolha explícita para tornar verificável a expressão “rota otimizada” do enunciado.

1. Parte 1: obter a grade pelo serviço `/get_map`, identificar início e alvo, executar A* com distância Manhattan e mover o robô com `/move_command`. Comparar o comprimento da rota com BFS, que é ótimo para custos unitários.
2. Parte 2: a partir de uma origem relativa conhecida, registrar células livres, bloqueadas e ainda desconhecidas pelos sensores em `/culling_games/robot_sensors`; explorar células alcançáveis com busca em profundidade e retorno. Não usar `/get_map` como entrada para o mapeamento. Preservar a localização do alvo ao detectá-lo. Como o simulador termina o jogo ao entrar no alvo, planejar a exploração sem entrar nele até que a informação necessária seja obtida. Retornar ao início durante a exploração, calcular a rota no mapa construído e reproduzi-la; o retorno evita depender do reset assíncrono do simulador.
3. Avaliação: testar rotas válidas, menor custo, situações sem rota e vários mapas; comparar os custos e observar a execução real no simulador. Rotas ótimas podem ter o mesmo comprimento e percursos diferentes; para afirmar reprodução literal, será necessário fixar a ordem de desempate e confirmar a mesma sequência.

A comunicação ROS é assíncrona: confirmar sucesso do movimento e usar uma leitura de sensor correspondente à nova posição antes de atualizar o mapa. Coordenadas e valores observados devem ser validados na integração.

O escopo não exige SLAM físico, odometria real nem reconstrução 3D.

# Como executar e avaliar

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

## Ajuste no simulador

O laço gráfico de `src/cg/cg/Game.py` foi limitado a 60 quadros por segundo
com `pygame.time.Clock().tick(60)`. Sem esse limite, observamos uso de uma CPU
inteira e interrupção de respostas do serviço de movimento no teste sem janela.
Após o ajuste, a parte 1 completou o mapa `1.csv` com 102 movimentos no ambiente
ROS 2 testado. O teste indica que o ajuste resolveu esse cenário, mas não prova
que toda falha de comunicação tenha a mesma causa.

## Janela gráfica no Linux (X11/Xwayland)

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

# Navegação autônoma em labirinto

**Aluno:** Vinícius Rangel Marques dos Santos

**Turma:** T16

Projeto de navegação autônoma em um labirinto, desenvolvido em Python e ROS 2 com o simulador [Culling Games](https://github.com/rmnicola/culling_games).

A solução está dividida em duas partes:

1. **Mapa conhecido:** recebe a grade do simulador e utiliza A* para encontrar e executar uma rota até o alvo.
2. **Exploração:** constrói um mapa com os sensores, explora o espaço alcançável com busca em profundidade (DFS), retorna ao início e executa a rota calculada no mapa observado.

A busca em largura (BFS) é usada nos testes como referência para o custo das rotas. Os resultados das duas partes podem ser comparados pelo script do projeto.

## Estrutura do projeto

```text
Ponderada-NavAut/
├── README.md                  # Apresentação e instruções iniciais
├── .docs/                     # Documentação do projeto
└── src/                       # Workspace ROS 2
    ├── Containerfile          # Ambiente com ROS 2 e Pygame
    ├── docs/evidencias/       # Resultados dos mapas testados
    ├── scripts/               # Comparação de rotas
    ├── tests/                 # Testes dos algoritmos
    └── src/                   # Pacotes ROS 2
        ├── cg/                # Simulador e mapas
        ├── cg_interfaces/     # Mensagens e serviços
        ├── cg_teleop/         # Controle manual
        └── nav_autonoma/      # Planejamento, exploração e nó ROS
```

## Como executar

É necessário ter **Podman** instalado e acesso à internet para obter a imagem ROS 2. Os comandos abaixo executam o simulador **sem janela gráfica**. Para visualizar o labirinto, consulte as instruções de [execução com janela](.docs/EXECUCAO.md#janela-gráfica-no-linux-x11xwayland).

Clone o repositório e entre no workspace:

```bash
git clone https://github.com/vinnywy/Ponderada-NavAut.git
cd Ponderada-NavAut/src
```

Construa a imagem e compile os pacotes:

```bash
podman build -t navegacao-ros:local -f Containerfile .
podman run --rm -v "$PWD:/workspace:Z" -w /workspace localhost/navegacao-ros:local bash -lc 'source /opt/ros/jazzy/setup.bash && colcon build'
```

Inicie um contêiner e o simulador com o mapa `1.csv`:

```bash
podman run -d --name nav-aula -v "$PWD:/workspace:Z" -w /workspace \
  -e SDL_VIDEODRIVER=dummy -e SDL_AUDIODRIVER=dummy \
  localhost/navegacao-ros:local sleep infinity
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run cg maze -- --map 1.csv'
```

Deixe o simulador aberto e, em **outro terminal**, execute a parte 1:

```bash
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte1'
```

Encerre o simulador com `Ctrl+C` no primeiro terminal e inicie novamente o **mesmo mapa**, usando o comando `ros2 run cg maze` apresentado acima. Depois, no outro terminal, execute a parte 2 e compare os resultados, estando na pasta `Ponderada-NavAut/src`:

```bash
podman exec -it nav-aula bash -lc 'source /opt/ros/jazzy/setup.bash; source install/setup.bash; ros2 run nav_autonoma parte2'
python3 scripts/comparar_rotas.py rota_parte1.json mapa_explorado.json
```

Para encerrar o ambiente, pare o simulador e execute `podman stop nav-aula` seguido de `podman rm nav-aula`. A [documentação de execução](.docs/EXECUCAO.md) contém os detalhes, testes e limitações.

## Documentação

Os arquivos Markdown estão na pasta [`.docs/`](.docs/):

- [Visão geral](.docs/VISAO_GERAL.md): funcionamento das duas partes e arquivos gerados.
- [Ambiente](.docs/AMBIENTE.md): dependências e preparação do contêiner.
- [Execução](.docs/EXECUCAO.md): instruções completas, testes e visualização gráfica.
- [Especificação](.docs/ESPECIFICACAO.md): requisitos, decisões e critérios de aceitação.
- [Avaliação](.docs/AVALIACAO.md): resultados, evidências e limitações observadas.
- [Simulador original](.docs/SIMULADOR_ORIGINAL.md): serviços, sensores e controle do Culling Games.
- [Proposta inicial](.docs/PROPOSTA.md): planejamento e hipóteses iniciais.

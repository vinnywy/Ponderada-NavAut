# Ambiente da atividade

Este diretório contém o simulador original, obtido de https://github.com/rmnicola/culling_games, e o harness descrito em [HARNESS.md](HARNESS.md). A solução das partes 1 e 2 ainda será desenvolvida. O remoto original foi nomeado `upstream`; configure seu próprio `origin` quando criar seu repositório.

O ROS 2 Jazzy, colcon e Pygame foram preparados na imagem local `localhost/navegacao-ros:local` usando Podman. Eles estão dentro do contêiner, não instalados no sistema hospedeiro. Para reproduzir a imagem, execute na raiz:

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

O comando `ros2 run cg maze -- --map test.csv` inicia o jogo; a janela gráfica requer configuração de acesso ao display do hospedeiro. A compilação e uma chamada ao serviço `/get_map` foram verificadas com SDL em modo sem janela. Esse teste não demonstra a interface gráfica nem a solução da ponderada.

O hook de Git está ativado nesta cópia (`core.hooksPath=.githooks`); configurações Git locais não acompanham clones. Consulte HARNESS.md para ativá-lo em outras cópias.

Para executar as duas partes e comparar os resultados, consulte [docs/EXECUCAO.md](docs/EXECUCAO.md). A especificação está em [docs/ESPECIFICACAO.md](docs/ESPECIFICACAO.md).

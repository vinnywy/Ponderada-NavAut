# Ambiente da atividade

Este diretório contém a solução e o simulador original, obtido de https://github.com/rmnicola/culling_games.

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

O comando `ros2 run cg maze -- --map test.csv` inicia o jogo; a janela gráfica requer configuração de acesso ao display do hospedeiro. A compilação e uma chamada ao serviço `/get_map` foram verificadas com SDL em modo sem janela. Esse teste não demonstra a interface gráfica nem a solução da ponderada.


Para executar as duas partes e comparar os resultados, consulte [EXECUCAO.md](EXECUCAO.md). A especificação está em [ESPECIFICACAO.md](ESPECIFICACAO.md).

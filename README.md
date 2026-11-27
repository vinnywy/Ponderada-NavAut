# Navegação autônoma em labirinto

Vinícius Rangel Marques dos Santos, turma T16.

O projeto usa Python e ROS 2 para resolver um labirinto no simulador Culling Games. Na primeira parte, o robô recebe o mapa completo e usa A* para achar a menor rota até o alvo. Na segunda, ele explora o labirinto com DFS, monta o mapa a partir dos sensores e volta ao início. Depois, usa A* sobre o mapa que construiu. A BFS serve de referência nos testes para conferir o custo das rotas.

Nos mapas `1.csv` e `2.csv`, as duas partes percorreram a mesma sequência de 102 movimentos em cada mapa. A demonstração mostra a janela do simulador ao lado do mapa descoberto pelo robô. [Ver a demonstração da parte 2](.docs/DOCUMENTACAO.md#parte-2--exploração-e-reprodução)

## Estrutura do projeto

| Pasta | Conteúdo |
| --- | --- |
| `.docs/` | Documentação, capturas em `assets/` e resultados dos testes com o simulador em `evidencias/` |
| `src/` | Workspace ROS 2, com o `Containerfile`, os testes e o script de comparação |
| `src/src/` | Pacotes ROS 2. `cg` é o simulador, `cg_interfaces` define as mensagens e serviços, `cg_teleop` permite o controle manual e `nav_autonoma` contém a solução |

O primeiro `src/` é a raiz do workspace. O segundo é a pasta que contém os pacotes compilados pelo `colcon`.

O pacote `nav_autonoma` é a implementação da atividade. Ele usa os tópicos e serviços fornecidos pelo simulador. [O que desenvolvi e o que veio do Culling Games](.docs/DOCUMENTACAO.md#o-que-desenvolvi-e-o-que-veio-do-simulador)

## Como executar

Clone o repositório e entre na pasta do workspace. O ambiente usa Podman, ROS 2 Jazzy e Pygame.

```bash
git clone https://github.com/vinnywy/Ponderada-NavAut.git
cd Ponderada-NavAut/src
podman build -t navegacao-ros:local -f Containerfile .
```

O guia mostra como compilar os pacotes, abrir o simulador, executar as duas partes no mesmo mapa e comparar as rotas. [Execução e testes](.docs/DOCUMENTACAO.md#execução-e-testes)

## Declaração de uso de IA

Usei um assistente de código para entender o material e desenvolver a atividade. Primeiro planejei a solução, depois debati as alternativas e, por fim, implementei e validei as escolhas com testes. A IA me ajudou a construir a ponderada e a exercitar minha capacidade de analisar o problema, propor formas de implementação e justificar as decisões. [Exemplo desse processo na atividade](.docs/DOCUMENTACAO.md#como-usei-a-ia)

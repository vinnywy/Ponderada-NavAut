# Avaliação e evidências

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

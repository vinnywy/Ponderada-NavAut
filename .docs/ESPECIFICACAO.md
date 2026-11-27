# Especificação — navegação autônoma

## Fontes e escopo

O PDF da ponderada (página 1) exige usar o simulador ROS do repositório Culling Games, achar uma rota otimizada com mapa conhecido e mapear durante a navegação, demonstrando que o mapa construído permite reproduzir a rota. A entrega é um repositório acessível. A aula 04 apresenta grade de ocupação, A*, Dijkstra e heurísticas; o README do simulador documenta `/get_map`, `/move_command`, `/reset` e o tópico de sensores. As aulas são referência de conceitos, não exigem implementar SLAM físico ou reconstrução 3D nesta atividade.

## Decisões e hipóteses

- Custo: um por movimento cardinal. Otimizada significa menor número de movimentos. O A* usa Manhattan e ordem de desempate determinística. Busca em largura (BFS) fornece referência independente para verificar o custo.
- O mapa conhecido vem de `/get_map` na parte 1. Na parte 2, a construção do mapa usa apenas sensores locais e movimentos confirmados, sem consultar `/get_map` nem arquivo de mapa. A posição inicial pode ser adotada como origem relativa; não precisamos conhecer coordenadas globais.
- As células observadas são livres, bloqueadas ou alvo; desconhecido não é tratado como livre. O sensor informa oito vizinhos, mas o robô se move apenas em quatro direções.
- Ao alcançar o alvo o jogo termina e ignora movimentos seguintes. Logo a exploração deve registrar o alvo sem entrar nele, explorar o espaço alcançável sem atravessá-lo e somente depois executar a rota. Qualquer rota simples até o alvo está inteiramente nesse espaço, salvo o último passo.
- Coordenadas de mapas construídos podem ser relativas; a comparação relevante é a sequência de movimentos ou o custo. Se houver rotas ótimas empatadas, ordenação determinística compartilhada permite comparar sequências.

## Critérios de aceitação

1. Um programa ROS carrega o mapa atual pelo serviço, encontra uma rota válida e mínima e a executa, confirmando o sucesso de cada movimento.
2. Outro programa constrói um mapa pela percepção durante exploração; não usa a grade completa nem a posição do alvo fornecida pelo serviço de movimento para planejar a exploração. Persiste o mapa, retorna ao ponto de partida pelo próprio percurso de exploração e executa a rota calculada a partir dele. Essa volta substitui o reset, cuja aplicação no simulador é assíncrona.
3. O caminho só atravessa células livres e termina no alvo; sem rota ou falha de serviço deve produzir erro claro, não sucesso falso.
4. Para o mesmo mapa e início, a rota baseada no mapa explorado reproduz a sequência da parte 1, com desempate igual; BFS confirma a otimalidade para custos unitários. São previstos testes em mapas com paredes, ciclos, alvo adjacente e ausência de rota.
5. O projeto documenta ambiente, execução e limitações; testes unitários cobrem algoritmos e é feita demonstração no simulador ROS real quando o ambiente permitir. Resultados são registrados separadamente de hipóteses e da compilação.

## Etapas

1. Especificar contratos e critérios (este documento).
2. Implementar e testar planejamento e exploração isoladamente.
3. Integrar serviços e tópico ROS 2, compilar e executar as duas partes no simulador.
4. Avaliar resultados e documentação, inclusive igualdade das rotas e comportamento em erros; registrar evidências reproduzíveis.

# Como funciona a física dos carros

O Tokyo Xtreme Racer 2025 não usa a física de veículos pronta da Unreal Engine. Ele tem a sua própria, e estas páginas explicam como ela funciona, a partir do que encontramos lendo os arquivos e o programa do jogo. Não é preciso saber mais matemática que a da escola.

1. [Speed Metric](speed-metric.md): o que o número quer dizer e como o jogo chega nele
2. [Motor, turbo e nitro](motor-e-turbo.md): de onde vem o torque e por que a pressão demora
3. [Aderência](aderencia.md): quanta força um pneu aguenta, patinação, TCS e tração nas quatro rodas
4. [Suspensão e alinhamento](suspensao.md): molas, amortecedores, barras estabilizadoras, cambagem e convergência
5. [Freios, diferencial e ar](freios-diferencial-aero.md): distância de parada, LSD, arrasto, downforce e vácuo
6. [Trânsito](transito.md): quantos carros aparecem, onde, a que distância e a que velocidade
7. [O que não faz nada](o-que-nao-faz-nada.md): ajustes sem efeito e alguns deslizes no código do jogo
8. [Como funciona a busca de marchas](otimizador.md): esta parte é nossa, não do jogo

## Quanta certeza temos

- **Lido no código.** A maior parte das fórmulas e tabelas. Elas saíram do próprio jogo, versões 1.5 e 1.6.
- **Medido.** O Speed Metric foi comparado com a tela do jogo: 5 de 5 leituras exatas no Fairlady Z (Z33), e diferença de até cerca de 0,4 no Skyline GT-R (BNR34).
- **Suposição.** Está avisado onde aparece.

Uma atualização do jogo pode mudar qualquer coisa daqui. O simulador está em [`utils/speed_metric.py`](../../utils/speed_metric.py).

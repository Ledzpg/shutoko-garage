# Como funciona a física dos carros

O Tokyo Xtreme Racer 2025 não usa a física de veículos pronta da Unreal Engine. Ele tem a sua própria, e estas páginas explicam como ela funciona, a partir do que encontramos lendo os arquivos e o programa do jogo. Cada página começa com a explicação em palavras simples, sem mais matemática que a da escola. No fim vêm as fórmulas do jogo, os nomes das funções, os valores de cada peça e o que a análise do código mostrou.

1. [Speed Metric](speed-metric.md): o que o número quer dizer e como o jogo chega nele
2. [Motor, turbo e nitro](motor-e-turbo.md): de onde vem o torque e por que a pressão demora
3. [Aderência](aderencia.md): quanta força um pneu aguenta, patinação, TCS e tração nas quatro rodas
4. [Suspensão e alinhamento](suspensao.md): molas, amortecedores, barras estabilizadoras, cambagem e convergência
5. [Freios, diferencial e ar](freios-diferencial-aero.md): distância de parada, LSD, arrasto, downforce e vácuo
6. [Trânsito](transito.md): quantos carros aparecem, onde, a que distância e a que velocidade
7. [O que não faz nada](o-que-nao-faz-nada.md): ajustes sem efeito e alguns deslizes no código do jogo
8. [Como funciona a busca de marchas](otimizador.md): esta parte é nossa, não do jogo

## O que a análise encontrou

| Assunto | O que o código mostra | Fórmulas |
| :--- | :--- | :--- |
| Speed Metric | É uma corrida em linha reta com 60 passos por segundo. Não conta aderência, turbo nem nitro. | [ver](speed-metric.md#fórmulas-e-análise-do-código) |
| Turbo | A turbina tem velocidade própria, e a pressão é o quadrado dela. | [ver](motor-e-turbo.md#fórmulas-e-análise-do-código) |
| Pneus | A traseira tem 1,4 vez a aderência lateral da peça, e a dianteira, 1. O carro tende a sair de frente. | [ver](aderencia.md#fórmulas-e-análise-do-código) |
| Suspensão | O amortecedor no 0 já é o amortecimento crítico. A barra não passa peso entre os pneus. | [ver](suspensao.md#fórmulas-e-análise-do-código) |
| Freios | A frente faz de 80 a 87% da força. O calor não tira freio. | [ver](freios-diferencial-aero.md#fórmulas-e-análise-do-código) |
| LSD | A peça melhor só reage mais rápido. A força vem do menu. | [ver](freios-diferencial-aero.md#diferencial) |
| Vácuo | Corta até 70% do arrasto e alcança 1 segundo. | [ver](freios-diferencial-aero.md#vácuo) |
| Trânsito | Os carros não trocam de faixa. Buzina e congestionamento estão desligados. | [ver](transito.md#fórmulas-e-análise-do-código) |
| Ajustes sem efeito | Sete ajustes e sistemas que a física ignora. | [ver](o-que-nao-faz-nada.md#fórmulas-e-análise-do-código) |

## Como lemos o jogo

Boa parte da física está nos *Blueprints*, os scripts da Unreal Engine, e o resto está no programa do jogo. Nós lemos os dois e refizemos as contas fora dele. Os nomes em `letra de código` são os que o próprio jogo usa, inclusive com os erros de digitação dele, como `TorqueBalane`. `BP_GameVehicle` e `BP_BaseVehicleX` são o carro, e `BPFL_SelectedCar` é onde as peças viram números.

Nas fórmulas, as medidas são metros, segundos, quilos e newtons, a não ser que a página diga outra coisa.

## Quanta certeza temos

- **Lido no código.** A maior parte das fórmulas e tabelas. Elas saíram do próprio jogo, versões 1.5 e 1.6.
- **Conferido com a tela do jogo.** O Speed Metric bateu em todas as 11 leituras, até a segunda casa decimal, em três carros: Fairlady Z (Z33), Skyline GT-R (BNR34) e Sprinter Trueno (AE86).
- **Calculado.** Onde está escrito "no nosso simulador", o resultado vem dessas mesmas fórmulas, sempre com pneus novos.

Uma atualização do jogo pode mudar qualquer coisa daqui. O simulador está em [`utils/speed_metric.py`](../../utils/speed_metric.py).

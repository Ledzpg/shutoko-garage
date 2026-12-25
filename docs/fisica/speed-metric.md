# Speed Metric

[Índice](README.md) · Próxima: [Motor, turbo e nitro](motor-e-turbo.md)

O Speed Metric é a velocidade máxima mais um prêmio por chegar rápido a 150 km/h:

> **Speed Metric = velocidade máxima (km/h) + 1000 ÷ tempo de 0 a 150 km/h (s)**, cortado em duas casas

Um carro que chega a 260 km/h e leva 12,9 s até os 150 faz 260 + 77 = 337. Com todas as peças no máximo, o mesmo carro faz 363 km/h e 4,6 s: 363 + 218 = 581.

![Aceleração do Skyline GT-R com peças originais e com as melhores peças](../img/speed-metric.pt.svg)

O prêmio cresce rápido quando o tempo já é curto. Baixar de 13 s para 12 s vale 6 pontos; de 5 s para 4 s, 50.

## A corrida por trás do número

O jogo não usa uma tabela. Ele anda com o carro em linha reta no papel, 60 passos por segundo:

1. **Empurrão.** Torque do motor × marcha × relação final ÷ raio do pneu.
2. **Arrasto.** `0,645 × Cd × área frontal × (velocidade − 1)²`, com a velocidade em m/s.
3. **Rolamento.** Proporcional ao peso. Pneus melhores rolam mais livres: o coeficiente cai de 10 para 6,5.
4. **Velocidade.** O que sobra do empurrão, dividido pelo peso do carro mais 100 kg do piloto.
5. **Troca.** 200 rpm antes do limite de giro. Durante a troca não há empurrão.

![Empurrão e arrasto conforme a velocidade sobe: onde se encontram está a velocidade máxima](../img/drag.pt.svg)

## O que essa corrida deixa de fora

Ela supõe aderência perfeita, turbo já cheio e nenhum nitro. Por isso o Speed Metric **não diz nada sobre**:

- aderência, desgaste dos pneus, suspensão, freios, diferencial
- patinação, mesmo quando uma 1ª muito curta só queimaria borracha
- quanto tempo o turbo leva para encher
- nitro

Dois carros com o mesmo número podem ser muito diferentes de guiar. Um acerto feito só para aumentar o número costuma ser pior na pista, e é por isso que o programa também tem uma [busca equilibrada](otimizador.md).

## O que mais mexe nele

| Peça | Da original à melhor |
| :--- | :--- |
| Motor, admissão, escape | mais torque; admissão e escape rendem mais quando o nível combina com o do motor |
| Câmbio e embreagem | cada troca cai de 1,4 s para 0,3 s, mais 5% de torque nas rodas |
| Carroceria | 25% menos arrasto, até 15% menos peso, mais 5% de torque nas rodas |
| Pneus | menos resistência ao rolamento (a aderência não conta aqui) |
| Marchas | de graça, e valem dezenas de pontos |

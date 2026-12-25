# Como funciona a busca de marchas

[Índice](README.md) · Anterior: [O que não faz nada](o-que-nao-faz-nada.md)

Esta parte não é do jogo. É como o Shutoko Garage usa as regras das outras páginas para procurar marchas melhores.

## A ideia

O programa consegue andar com o carro no papel em poucos milésimos de segundo. Então ele experimenta: muda um pouco uma marcha, anda de novo e fica com a mudança se o resultado for melhor. Ele começa de vários conjuntos de marchas, continua a partir dos três melhores e dá passos cada vez menores, até 0,001, o mesmo passo do jogo.

## Dois objetivos

- **Maior Speed Metric** olha só para o número. Pode terminar com uma 1ª tão curta que patinaria, porque o [Speed Metric](speed-metric.md) não enxerga a aderência.
- **Equilibrado**, o padrão, também conta como o carro anda. Ele tira pontos de intervalos desiguais entre as marchas e de uma 1ª que os pneus não seguram, e olha o tempo de 59 a 150 km/h, que é como as batalhas começam. Aceita um número um pouco menor quando a largada melhora de verdade.

## As regras que ele segue

- Toda marcha fica dentro do que o jogo permite e, a menos que você escolha outra coisa, dentro da faixa que ele recomenda.
- **1ª marcha pela aderência.** Ele calcula quão curta a 1ª pode ser antes de os pneus soltarem, com os seus pneus, a sua tração e o TCS, e nunca a deixa mais longa que 115 km/h.
- **Ele não troca o bom pelo pior.** Se as suas marchas já ganham do que ele achou, nada muda.
- **Limite de Speed Metric.** Para oponentes com limite, ele pode ficar abaixo de um número que você escolhe.

## Carros para um oponente com limite

Para montar um carro abaixo de um limite, o programa mantém os melhores pneus, freios, suspensão e carroceria, porque aderência e freio não contam para o número. Depois experimenta cada nível de motor com várias relações finais e escolhe o par que percorre os primeiros 3 km em menos tempo.

## O que ele não sabe

A largada é em linha reta, com pneus novos, e não simula a carroceria se mexendo sobre a suspensão. Os números da tela ficam perto, mas a pista tem a última palavra.

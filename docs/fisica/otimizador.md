# Como funciona a busca de marchas

[Índice](README.md) · Anterior: [O que não faz nada](o-que-nao-faz-nada.md)

Esta parte não é do jogo. É como o Shutoko Garage usa as regras das outras páginas para procurar marchas melhores.

## A ideia

O programa consegue andar com o carro no papel em poucos milésimos de segundo. Então ele experimenta: muda um pouco uma marcha, anda de novo e fica com a mudança se o resultado for melhor. Ele começa de vários conjuntos de marchas e dá passos cada vez menores. Tudo é calculado na hora, com as peças que estão no carro, em qualquer combinação: motor nível 9 com o resto no nível 3, por exemplo.

## Dois objetivos

- **Maior Speed Metric** olha só para o número. Pode terminar com uma 1ª tão curta que patinaria, porque o [Speed Metric](speed-metric.md) não enxerga a aderência.
- **Equilibrado**, o padrão, procura um conjunto que sirva para o mapa inteiro, porque os oponentes aparecem em todo lugar. O programa simula uma batalha e fica com as marchas que a terminam antes:
  1. a arrancada de 59 a 150 km/h, que é como as batalhas começam, com o turbo enchendo, o nitro, as trocas e os pneus patinando;
  2. mais 5 km no limite, metade no ritmo do C1 e metade no do Wangan, com as curvas, as subidas e as freadas de cada pista.

  Marchas curtas demais perdem no Wangan, e longas demais perdem na arrancada. É o mesmo cálculo dos botões C1 e Wangan, que por isso dão as mesmas marchas.

## As regras que ele segue

- Toda marcha fica dentro do que o jogo permite e, a menos que você escolha outra coisa, dentro da faixa que ele recomenda.
- **Cada marcha tem função.** A 1ª passa da velocidade em que a batalha começa, e cada marcha chega a pelo menos 3% mais que a anterior.
- **A 1ª é escolhida pela simulação.** Uma 1ª curta demais patina e perde tempo na arrancada. Um carro pode ter mais de uma 1ª boa, então a busca parte de dez delas, entre 68 e 190 km/h, e segue as seis melhores. Se preferir, desmarque a opção e dê os limites.
- **Ele não troca o bom pelo pior.** Se as suas marchas já ganham do que ele achou, nada muda.
- **Limite de Speed Metric.** Para oponentes com limite, ele pode ficar abaixo de um número que você escolhe.

## Carros para um oponente com limite

Para montar um carro abaixo de um limite, o programa mantém os melhores pneus, freios, suspensão e carroceria, porque aderência e freio não contam para o número. Depois, com as marchas originais, experimenta cada nível de motor com várias relações finais e escolhe o par que percorre os primeiros 3 km em menos tempo.

## O que ele não sabe

A conta usa pneus novos e não tem trânsito. As curvas usam uma regra simples, com a aderência dos pneus da frente e o peso. Em 40 combinações sorteadas de carro e peças, o tempo da batalha ficou de 1% a 4% menor que no nosso simulador completo. Isso quase não muda a escolha: em 10 casos, as marchas do programa perderam no máximo 0,4% para uma busca feita no simulador completo. Os números da tela ficam perto, mas a pista tem a última palavra.

## Fórmulas

O equilibrado procura o menor tempo de uma batalha de 5 km, com `p` os segundos por quilômetro em cada pista:

```math
t_{batalha} = t_{59 \rightarrow 150} + \text{2,5} \cdot (p_{C1} + p_{Wangan})
```

As pistas estão guardadas em trechos de 25 m, com a subida e a velocidade em que um carro de referência faz cada curva. O programa a ajusta ao seu carro:

```math
v_{curva} = v_{ref} \cdot \left(\frac{g}{\text{1,5}}\right)^{\text{0,53}} \cdot \left(\frac{m}{m_{melhor}}\right)^{-\text{0,28}}
```

`g` é a aderência lateral dos pneus da frente (1,5 no melhor nível), `m` o peso com as suas peças e `m_melhor` o peso com as melhores. Antes de cada curva ele freia a tempo:

```math
v_{antes} = \min\left(v_{curva},\ \sqrt{v_{depois}^2 + 2 \cdot a_{freio} \cdot 25}\right)
```

Entre as curvas, usa as mesmas fórmulas de [empurrão, arrasto e rolamento](speed-metric.md#fórmulas-e-análise-do-código) do jogo, com o empurrão limitado pela [aderência](aderencia.md#fórmulas-e-análise-do-código) e a subida somada.

Um conjunto perde pontos quando a 1ª não passa de 65 km/h, quando uma marcha não chega a pelo menos 3% mais que a anterior, ou quando a queda entre duas marchas passa de 1,5 vez. Diferenças menores que 0,03 s não trocam as suas marchas.

O código está em [`utils/road_gears.py`](../../utils/road_gears.py).

---

[Índice](README.md) · Anterior: [O que não faz nada](o-que-nao-faz-nada.md)

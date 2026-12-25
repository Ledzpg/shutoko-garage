# Suspensão e alinhamento

[Índice](README.md) · Anterior: [Aderência](aderencia.md) · Próxima: [Freios, diferencial e ar](freios-diferencial-aero.md)

A suspensão decide como o peso se divide entre os quatro pneus a cada momento. Ela não cria aderência: ela mantém os pneus apoiados por igual.

## Molas

O jogo parte do peso que cada roda carrega e do curso da suspensão, e calcula uma mola que serve para aquele carro. O menu, de −5 a +5, vai de uma versão mais macia a uma mais dura dela, com 0 sendo a do próprio carro. Então **+2 não é a mesma mola em dois carros**. Uma peça de suspensão melhor endurece a faixa inteira.

No fim do curso há um batente de borracha, feito para segurar 4,5 vezes o peso.

## Amortecedores

A base deles é o *amortecimento crítico*, o valor exato em que o carro assenta sem ficar balançando: `2 × √(mola × massa)`. Molas mais duras já o aumentam sozinhas. O menu, de −15 a +15, vai abaixo e acima dessa base, e o **equilíbrio** divide o resultado: 50 é igual, acima de 50 freia mais a extensão, abaixo de 50 freia mais a compressão.

## Barras estabilizadoras

O jogo as chama de *stabilizers*. Elas só agem quando as rodas da esquerda e da direita estão em alturas diferentes, ou seja, em curva. De −5 a +5, a força vai de 1 a 3 vezes a base da barra, que acompanha a mola daquele eixo: uma mola mais dura também deixa a barra mais dura.

Aqui o jogo é diferente de um carro de verdade. A barra segura a carroceria, mas não passa peso de um pneu para o outro. Por isso endurecer um eixo **não** faz esse eixo perder aderência primeiro.

O que muda é a reação do carro quando você freia no meio da curva. No nosso simulador, o Skyline GT-R (BNR34) com tudo no 0 fecha a curva cerca de 15% ao frear. Com as barras em −5 são 10%, e em +5 são 19%.

## Altura

De −5 a +5 no menu. Até onde vai depende do carro, porque cada um tem os seus limites.

## Cambagem

Não é só aparência. Um pneu inclinado puxa de lado com uma força de `peso × ângulo ÷ 40°`, somada à do ângulo de deriva: 4° dão um décimo do peso. O mesmo valor no menu dá ângulos diferentes em carros diferentes, porque cada um tem o seu máximo.

**Cambagem negativa não é sempre melhor.** Neste jogo ela empurra cada roda para fora do carro, e o pneu de fora, que faz a maior parte do trabalho, perde força na curva.

Só que em muitos carros a própria suspensão inclina a roda conforme afunda, de 2° a 4° mesmo com o carro parado, e para o lado positivo. Nesses, um pouco de negativo na frente corrige o excesso. No nosso simulador, o melhor valor na dianteira ficou assim:

| Suspensão dianteira | Melhor cambagem no C1 | Exemplos |
| :--- | :---: | :--- |
| Inclina a roda ao afundar | −2 a −3 | AE86, 86, Vitz, WRX STI |
| Não inclina | 0 a +2 | Skyline GT-R (BNR34), RX-7 (FD3S) |

Passar muito disso custa caro: ±10 no menu deixou duas voltas no C1 de 3 a 15 segundos mais lentas. Atrás, a cambagem quase não muda o tempo.

## Convergência

Ela vira a roda de verdade, um grau por passo do menu, e o pneu passa a trabalhar torto o tempo todo. No nosso simulador, testamos ±1 em cada eixo dos 164 carros. Quase sempre o carro ficou mais lento, até 5 segundos em duas voltas no C1, e os desvios quase não melhoraram. A exceção foi −1 atrás em poucos carros, como o R35 e o LFA: eles ganharam no máximo 0,2 segundo. **O melhor é deixar em 0.**

## O carro tem ajuda

Dois sistemas que não aparecem no menu mantêm o carro de pé: uma força que empurra a carroceria de volta quando ela inclina demais, e um freio na rotação do carro que é mais forte com o volante reto e some conforme você esterça. É parte do motivo de os carros serem tão estáveis a 300 km/h.

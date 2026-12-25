# Suspensão e alinhamento

[Índice](README.md) · Anterior: [Aderência](aderencia.md) · Próxima: [Freios, diferencial e ar](freios-diferencial-aero.md)

A suspensão decide como o peso se divide entre os quatro pneus a cada momento. Ela não cria aderência: ela mantém os pneus apoiados por igual.

## Molas

O jogo parte do peso que cada roda carrega e do curso da suspensão, e calcula uma mola que serve para aquele carro. O menu, de −5 a +5, vai de uma versão mais macia a uma mais dura dela, com 0 sendo a do próprio carro. Então **+2 não é a mesma mola em dois carros**. Uma peça de suspensão melhor endurece a faixa inteira.

No fim do curso há um batente de borracha, feito para segurar 4,5 vezes o peso.

## Amortecedores

A base deles é o *amortecimento crítico*, o valor exato em que o carro assenta sem ficar balançando: `2 × √(mola × massa)`. Molas mais duras já o aumentam sozinhas. O menu, de −15 a +15, vai abaixo e acima dessa base, e o **balanço** divide o resultado: 50 é igual, acima de 50 freia mais a extensão, abaixo de 50 freia mais a compressão.

## Estabilizadores

Eles só agem quando as rodas da esquerda e da direita estão em alturas diferentes, ou seja, em curva. De −5 a +5, a força vai de 1 a 3 vezes a base da barra, que acompanha a mola daquele eixo: uma mola mais dura também deixa a barra mais dura.

O eixo mais duro é o que perde aderência primeiro. Frente mais dura: o carro sai mais de frente. Traseira mais dura: ele vira mais.

## Altura

De −5 a +5 no menu. Até onde vai depende do carro, porque cada um tem os seus limites.

## Cambagem

Não é só aparência. Um pneu inclinado puxa de lado com uma força de `peso × ângulo ÷ 40°`, somada à do ângulo de deriva: 4° dão um décimo do peso. O mesmo valor no menu dá ângulos diferentes em carros diferentes, porque cada um tem o seu máximo.

## Convergência

A roda gira na tela, e isso é o que conseguimos confirmar. O valor também entra no cálculo do pneu, mas esse cálculo nunca o lê. Não encontramos efeito direto na força do pneu.

## O carro tem ajuda

Dois sistemas que não aparecem no menu mantêm o carro de pé: uma força que empurra a carroceria de volta quando ela inclina demais, e um freio na rotação do carro que é mais forte com o volante reto e some conforme você esterça. É parte do motivo de os carros serem tão estáveis a 300 km/h.

# Aderência

[Índice](README.md) · Anterior: [Motor, turbo e nitro](motor-e-turbo.md) · Próxima: [Suspensão e alinhamento](suspensao.md)

Um pneu consegue empurrar com uma força de até

> **limite = peso sobre o pneu × aderência**

e a aderência para tracionar são três números multiplicados:

| Número | Valores |
| :--- | :--- |
| O carro | 1,45 em 162 dos 164 carros; dois carros de oponentes têm menos em um dos eixos (1,35 e 1,25) |
| Nível do pneu | 1,0, 1,2, 1,4, 1,6, 1,8, 2,0 |
| Composto | Hard (duro) 1,0, Medium (médio) 1,1, Soft (macio) 1,2 |

De lado, o valor próprio do carro varia bem mais, em geral maior atrás, e o nível do pneu vai de 1,0 a 1,5. **O composto quase não muda a aderência em curva**: o Soft ajuda mesmo é a colocar a potência no chão. O jogo usa um composto só para as quatro rodas. A largura do pneu não muda a aderência para tracionar.

## O peso se move

Ao acelerar, o peso vai para trás: `transferência = massa × aceleração × altura do centro de gravidade ÷ entre-eixos`. Isso ajuda a largada de um carro de tração traseira e atrapalha a de um de tração dianteira.

## Um orçamento para dois trabalhos

O que o pneu gasta empurrando para a frente ele não pode gastar segurando a curva:

![Elipse de atrito: quanto mais força para tracionar, menos sobra para a curva](../img/friction-ellipse.pt.svg)

Usar metade do limite de tração ainda deixa 87% para a curva. Usar 90% deixa 44%. **Se a roda patina, a curva fica com zero.** É por isso que um carro de tração traseira sai de lado na hora quando você acelera demais.

## Ângulo de deriva

Para fazer força lateral, o pneu precisa apontar um pouco para fora de onde está indo. A força cresce até 20°, rápido no começo: 58% a 5° e 88% a 10°. Depois do pico ela cai devagar, e por isso as derrapagens são fáceis de segurar.

![Força lateral conforme o ângulo de deriva](../img/slip-angle.pt.svg)

## Desgaste

Cada composto mantém a aderência até metade da vida. Dali em diante ela cai em linha reta até 0,6.

![Aderência de cada composto conforme o pneu gasta](../img/tyre-wear.pt.svg)

A vida é 80 no Soft, 140 no Medium e 200 no Hard, na unidade do jogo. A cada metro, cada pneu perde:

> **desgaste = 0,003 × (peso no pneu ÷ peso parado) × (1 + uso da tração) × (1 + derrapagem) × (1 + patinação)**

A distância conta, a velocidade não entra direto. Só que em alta velocidade o pneu motriz trabalha perto do limite de tração, e isso chega a quase dobrar a perda.

**Quando gasta** depende da opção do jogo que mostra a temperatura de óleo e água:

- **Ligada:** o pneu gasta sempre, também fora das batalhas, em metade desse ritmo.
- **Desligada:** só gasta em batalha, no ritmo cheio.

## TCS

- **Ligado:** quando o empurrão passa do limite, a roda ainda entrega o limite. Se duas ou mais rodas patinam, o acelerador também é cortado e volta em meio segundo.
- **Desligado:** enquanto o empurrão passa do limite, aquela roda não entrega **nada**, nem para a frente nem de lado.

Então, com um carro forte, o TCS ligado é mais rápido, a menos que você dose muito bem o acelerador. Só a chave ON/OFF conta; veja [o que não faz nada](o-que-nao-faz-nada.md).

## Tração nas quatro rodas

A divisão de torque é a parte que vai para **trás**: 80:20 no menu quer dizer 80% na frente e 20% atrás. Isso é só o ponto de partida, porque o diferencial central muda a divisão. São quatro tipos:

- **ATTESA (GT-R):** manda torque para a frente quando a traseira chega perto do limite, até a metade.
- **DCCD (WRX STI):** vai para 50:50 conforme você acelera em linha reta.
- **ACD (Lancer Evolution):** parte sempre de 50:50, e **a divisão do menu não conta**. Ele trava conforme você acelera em linha reta, solta conforme você vira o volante e trava de novo quando você contraesterça. O freio de mão o solta por inteiro.
- **Comum (os outros carros 4x4):** parte da divisão do menu e manda mais torque para o eixo com mais aderência, até onde o LSD central permite.

A divisão muda três coisas ao mesmo tempo. Mais torque atrás melhora um pouco o tempo no C1, deixa o carro fechar mais a curva ao frear e gasta mais os pneus de trás. Perto de 50:50 os quatro pneus gastam por igual e duram mais. No nosso simulador, o melhor equilíbrio ficou por volta de 60% atrás no C1 e 50% no Wangan. Nos carros com DCCD e ACD não sugerimos valor, porque o próprio carro decide a divisão.

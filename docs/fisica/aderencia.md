# Aderência

[Índice](README.md) · Anterior: [Motor, turbo e nitro](motor-e-turbo.md) · Próxima: [Suspensão e alinhamento](suspensao.md)

As fórmulas do jogo, com os nomes das funções e os valores de cada peça, estão no fim da página: [Fórmulas e análise do código](#fórmulas-e-análise-do-código).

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

A divisão muda três coisas ao mesmo tempo. Mais torque atrás melhora um pouco o tempo no C1, deixa o carro fechar mais a curva ao frear e gasta mais os pneus de trás. Perto de 50:50 os quatro pneus gastam por igual e duram mais. No nosso simulador, o melhor equilíbrio ficou na maioria das vezes entre 70% e 80% atrás no C1 e em 50% no Wangan. Com as melhores peças, mais da metade dos carros ficou com 100% atrás no C1. Nos carros com DCCD e ACD não sugerimos valor, porque o próprio carro decide a divisão.

## Fórmulas e análise do código

A força de cada pneu sai de `UTireModelComponent::UpdateParameter`, e o peso sobre ele, de `USusModelComponent::Update`.

### O limite de tração

```math
F_{max} = N \cdot \mu_{carro} \cdot k_{nivel} \cdot k_{comp}
```

```math
N = \text{9,8} \cdot (n \cdot m_s + m_w) \qquad 0 \leq n \leq 3
```

`n` é quanto a mola empurra, comparado ao carro parado: nunca passa de 3. `m_s` é a massa apoiada na roda e `m_w` a do conjunto roda e pneu.

| Nível do pneu | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Tração | 1,0 | 1,2 | 1,4 | 1,6 | 1,8 | 2,0 |
| De lado | 1,0 | 1,1 | 1,2 | 1,3 | 1,4 | 1,5 |

### O peso que se move

```math
\Delta N = \frac{m \cdot a \cdot h}{L}
```

```math
h = \text{0,5} \cdot h_{carro} \cdot \left(1 - \frac{c_{carr}}{100}\right) \qquad w_f = \text{0,5} + \text{0,5} \cdot (w_{f,carro} - \text{0,5})
```

O jogo usa **metade** da altura do centro de gravidade da ficha do carro, e também metade do desequilíbrio entre os eixos: um carro com 60% do peso na frente se comporta como um de 55%. A carroceria ainda baixa a altura em 3, 3, 4, 4 e 10%, do nível 1 ao 5.

### A força lateral

```math
f(\alpha) = 1 - \left(1 - \frac{\alpha}{20}\right)^3 \qquad (\alpha < 20^\circ)
```

```math
f(\alpha) = 1 - \left(\frac{\alpha - 20}{160}\right)^2 \qquad (\alpha \geq 20^\circ)
```

```math
F_y = f(\alpha) \cdot \mu_{lat} \cdot N \cdot \min\left(\frac{v}{10},\ 1\right)
```

```math
\mu_{lat} = \mu_{lat,carro} \cdot k_{lat} \cdot k_{eixo}
```

- **α** é o ângulo de deriva em graus, e a velocidade **v** está em m/s: abaixo de 36 km/h a força diminui.
- **μ do carro** vai de 0,72 a 1,29 na frente e de 0,80 a 1,54 atrás.
- **k_eixo** é 1,0 na frente e **1,4 atrás**, em todos os carros.

O que já foi gasto na tração diminui o máximo:

```math
F_{y,max} = \mu_{lat} \cdot N \cdot \sqrt{1 - \left(\frac{F_x}{F_{max}}\right)^2}
```

Por cima disso entra uma resistência de arrastar o pneu de lado, a única parte em que o composto conta: `k_res` é 1,0 no Soft, 0,9 no Medium e 0,8 no Hard.

```math
F_{res} = k_{res} \cdot N \cdot \sin\alpha
```

### Desgaste

Por metro rodado:

```math
\Delta_{vida} = \text{0,003} \cdot k \cdot \frac{N}{N_0} \cdot \left(1 + \frac{|F_x|}{F_{max}}\right) \cdot (1 + |\sin\alpha|) \cdot (1 + |s|)
```

`N/N₀` é o peso no pneu dividido pelo peso parado, e `s` a patinação. `k` é 0,5 com a opção de temperatura ligada e 1 com ela desligada, em batalha. Depois da metade da vida, a aderência cai assim:

```math
g = \text{0,6} + (g_{novo} - \text{0,6}) \cdot \frac{vida}{vida_{max} / 2} \qquad \left(vida < \frac{vida_{max}}{2}\right)
```

| Composto | Soft | Medium | Hard |
| :--- | :-: | :-: | :-: |
| Aderência nova | 1,2 | 1,1 | 1,0 |
| Vida | 80 | 140 | 200 |
| Começa a cair em | 40 | 70 | 100 |

### TCS

Quando duas ou mais rodas motrizes patinam, `ComputeAcceleFromTRC` corta o acelerador `a` para

```math
a_{corte} = \text{0,5} \cdot a \cdot \frac{F_{max}}{F_{pedida}}
```

e o devolve em linha reta ao longo de 0,5 s. A chave ON/OFF também decide o que a roda que patina entrega: `F_max` com ela ligada, zero com ela desligada.

### Tração nas quatro rodas

`BP_GameVehicle::ApplyLsdCenter` calcula a parte do torque que vai para a **frente**.

**ATTESA**, quando a traseira passa de 50% do seu limite (se ela patinar, vai direto para 0,5):

```math
x_{frente} = \frac{F_{tras} - \text{0,5} \cdot F_{max,tras}}{F_{tras}}
```

**DCCD**, em linha reta, com `x₀` do menu e `a` o acelerador:

```math
x_{frente} = x_0 + (\text{0,5} - x_0) \cdot a
```

Nos dois, a cada passo o jogo anda 30% do caminho até o valor calculado.

**ACD**: parte de 0,5 e muda só o bloqueio. Ele é igual ao acelerador em linha reta, cai para `1 − volante` ao virar, sobe com `volante` ao contraesterçar e é zero com o freio de mão.

### O que a análise mostrou

- **O eixo da frente é quase sempre o limite.** Por causa do 1,4 atrás, o carro tende a sair de frente enquanto as rodas de trás não patinam.
- **Repetimos a conta do pneu 400 vezes com o próprio código do jogo**, em ângulos, pesos, velocidades e cambagens sorteados, para conferir as fórmulas acima.
- **A tração de 162 dos 164 carros é 1,45.** O que separa um carro do outro nas curvas é a aderência lateral, o peso e a posição dele.

---

[Índice](README.md) · Anterior: [Motor, turbo e nitro](motor-e-turbo.md) · Próxima: [Suspensão e alinhamento](suspensao.md)

# Suspensão e alinhamento

[Índice](README.md) · Anterior: [Aderência](aderencia.md) · Próxima: [Freios, diferencial e ar](freios-diferencial-aero.md)

As fórmulas do jogo, com os nomes das funções e os valores de cada peça, estão no fim da página: [Fórmulas e análise do código](#fórmulas-e-análise-do-código).

A suspensão decide como o peso se divide entre os quatro pneus a cada momento. Ela não cria aderência: ela mantém os pneus apoiados por igual.

## Molas

O jogo parte do peso que cada roda carrega e do curso da suspensão, e calcula uma mola que serve para aquele carro. O menu, de −5 a +5, vai de uma versão mais macia a uma mais dura dela, com 0 sendo a do próprio carro. Então **+2 não é a mesma mola em dois carros**. Uma peça de suspensão melhor endurece a faixa inteira.

No fim do curso há um batente de borracha, feito para segurar 4,5 vezes o peso.

## Amortecedores

A base deles é o *amortecimento crítico*, o valor exato em que o carro assenta sem ficar balançando: `2 × √(mola × massa)`. Molas mais duras já o aumentam sozinhas. O menu, de −15 a +15, vai abaixo e acima dessa base, e o **equilíbrio** divide o resultado: 50 é igual, acima de 50 freia mais a extensão, abaixo de 50 freia mais a compressão.

## Barras estabilizadoras

O jogo as chama de *stabilizers*. Elas só agem quando as rodas da esquerda e da direita estão em alturas diferentes, ou seja, em curva. De −5 a +5, a força vai de 1 a 3 vezes a base da barra, que acompanha a mola daquele eixo: uma mola mais dura também deixa a barra mais dura.

Aqui o jogo é diferente de um carro de verdade. A barra segura a carroceria, mas não passa peso de um pneu para o outro. Por isso endurecer um eixo **não** faz esse eixo perder aderência primeiro.

O que muda é a reação do carro quando você freia no meio da curva. No nosso simulador, o Skyline GT-R (BNR34) com as melhores peças e tudo no 0 fecha a curva cerca de 14% ao frear. Com as barras em −5 são 9%, e em +5 são 17%.

## Altura

De −5 a +5 no menu. Até onde vai depende do carro, porque cada um tem os seus limites.

## Cambagem

Não é só aparência. Um pneu inclinado puxa de lado com uma força de `peso × ângulo ÷ 40°`, somada à do ângulo de deriva: 4° dão um décimo do peso. Cada ponto do menu vale 1°, em qualquer carro.

**Cambagem negativa não é sempre melhor.** Neste jogo ela empurra cada roda para fora do carro, e o pneu de fora, que faz a maior parte do trabalho, perde força na curva.

Só que em muitos carros a própria suspensão inclina a roda conforme afunda, de 2° a 4° mesmo com o carro parado, e para o lado positivo. Nesses, um pouco de negativo na frente corrige o excesso. No nosso simulador, o melhor valor na dianteira ficou assim:

| Suspensão dianteira | Melhor cambagem no C1 | Exemplos |
| :--- | :---: | :--- |
| Inclina a roda ao afundar | −2 a −3 | AE86, 86, Vitz, WRX STI |
| Não inclina | 0 a +2 | Skyline GT-R (BNR34), RX-7 (FD3S) |

Passar muito disso custa caro: ±10 no menu deixou duas voltas no C1 de 2 a 14 segundos mais lentas. Atrás, a cambagem quase não muda o tempo.

## Convergência

Ela vira a roda de verdade, um grau por passo do menu, e o pneu passa a trabalhar torto o tempo todo. No nosso simulador, testamos ±1 em cada eixo dos 164 carros. Quase sempre o carro ficou mais lento, até 5 segundos em duas voltas no C1. Poucos ganharam tempo, como o R35 com −1 atrás, e no máximo 0,25 segundo. **O melhor é deixar em 0.**

## O carro tem ajuda

Dois sistemas que não aparecem no menu mantêm o carro de pé: uma força que empurra a carroceria de volta quando ela inclina demais, e um freio na rotação do carro que é mais forte com o volante reto e some conforme você esterça. É parte do motivo de os carros serem tão estáveis a 300 km/h.

## Fórmulas e análise do código

As molas e os amortecedores de cada carro são calculados em `BPFL_SelectedCar::Compute Suspension Tune` e `ComputeSuspensionBaseSpec`. O menu é aplicado em `BP_GameVehicle::RefrectionSettingInfo`.

### Mola

```math
c = \text{3,0} + c_{peca} + \frac{menu}{5}
```

```math
k = \frac{\text{0,5} \cdot \text{9,8} \cdot c \cdot m_{roda}}{\text{0,10}}
```

`m_roda` é a massa que a roda carrega, e 0,10 m é o curso de compressão, igual em todos os carros. O valor `c_peca` vem da peça:

| Nível da suspensão | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| c_peca | 0,0 | 0,4 | 0,8 | 1,2 | 1,6 | 2,0 |
| c no menu −5 / 0 / +5 | 2,0 / 3,0 / 4,0 | 2,4 / 3,4 / 4,4 | 2,8 / 3,8 / 4,8 | 3,2 / 4,2 / 5,2 | 3,6 / 4,6 / 5,6 | 4,0 / 5,0 / 6,0 |

Com o carro parado, a mola afunda `20 ÷ c` centímetros: 6,7 cm na original e 4 cm na melhor.

O batente entra a 7 cm de curso:

```math
k_{bat} = \frac{\text{4,5} \cdot \text{9,8} \cdot m_{roda}}{L_{bat}}
```

### Amortecedor

```math
C_{crit} = 2 \cdot \sqrt{k \cdot m_{roda}}
```

O jogo calcula três valores de `C`, sempre com a mola do mesmo ponto, e liga um ao outro com retas:

| Menu | −15 | 0 | +15 |
| :--- | :-: | :-: | :-: |
| Parte do amortecimento crítico | 0,7 | 1,0 | 1,3 |

O equilíbrio `b` (0 a 1) divide o resultado entre extensão e compressão:

```math
C_{ext} = 2 \cdot C \cdot b \qquad C_{comp} = 2 \cdot C \cdot (1 - b)
```

A força, com a velocidade `v` da haste em m/s, limitada a 0,6:

```math
F = \text{1,5} \cdot C \cdot v \quad (v \leq \text{0,1}) \qquad F = \text{0,15} \cdot C + \text{0,75} \cdot C \cdot (v - \text{0,1}) \quad (v > \text{0,1})
```

### Barra estabilizadora

```math
F_{barra} = \text{0,5} \cdot k_{barra} \cdot (s_{esq} - s_{dir}) \qquad k_{barra} = \text{0,25} \cdot k_{0} \cdot j
```

`k₀` é a mola daquele eixo com o menu em 0, `s` é o curso de cada lado, e `j` vai de 1 (menu −5) a 3 (menu +5). `Apply Anti Roll Bar` aplica essa força só na carroceria.

### Cambagem e convergência

Cada ponto do menu vale **1°** nas duas, em qualquer carro: a cambagem vai até 10° e a convergência até 5°.

```math
F_{camb} = N \cdot \min\left(\frac{|\gamma|}{40^\circ},\ 1\right)
```

A força da cambagem entra antes do limite lateral do pneu: ela pode tirar força no pico, mas não passar dele.

Em alguns tipos de suspensão, o curso `s` também inclina a roda, conforme o comprimento do braço:

```math
\gamma_{din} = \text{0,5} \cdot \text{57,3} \cdot \frac{s}{L_{braco}}
```

A convergência não tem fórmula própria. Ela gira a roda, e a força aparece no [ângulo de deriva](aderencia.md#ângulo-de-deriva).

### Direção

O volante vira menos conforme a velocidade sobe. Com `v` em m/s, a partir de 8 m/s (29 km/h):

```math
\delta_{max} = \max\left(\delta_{carro} \cdot \frac{15}{(v - 8) + 15},\ 10^\circ\right)
```

Se o carro sai de lado, o limite para contraesterçar aumenta até o ângulo da derrapagem. A roda de dentro vira mais que a de fora, com W a distância entre as rodas da frente e L o entre-eixos:

```math
\delta_{dentro} = \arctan\left(\frac{1}{\cot\delta_{fora} - W / L}\right)
```

### As ajudas

`AngularDampingControll` freia a rotação do carro, mais com o volante reto:

```math
D_{giro} = D_0 \cdot (1 - |volante|)
```

`RollSuppression` e `ForceRollSuppresion` empurram a carroceria de volta quando ela inclina ou empina além de um limite.

### O que a análise mostrou

- **O amortecedor no 0 já é o amortecimento crítico exato**, em todos os níveis de peça. No simulador, mexer nele quase não muda o tempo.
- **A barra não transfere peso entre os pneus.** O peso sobre o pneu vem só da mola.
- **A mola traseira é calculada com o coeficiente da dianteira.** É um engano no código, sem efeito hoje, porque nenhum carro tem os dois diferentes.
- **A cambagem funciona ao contrário de um carro de verdade.** Negativa, ela empurra a roda para fora do carro.

---

[Índice](README.md) · Anterior: [Aderência](aderencia.md) · Próxima: [Freios, diferencial e ar](freios-diferencial-aero.md)

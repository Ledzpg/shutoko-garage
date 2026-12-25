# Speed Metric

[Índice](README.md) · Próxima: [Motor, turbo e nitro](motor-e-turbo.md)

As fórmulas do jogo, com os nomes das funções e os valores de cada peça, estão no fim da página: [Fórmulas e análise do código](#fórmulas-e-análise-do-código).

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

## Fórmulas e análise do código

O jogo faz esta conta em `BPFL_VehicleCalculation::ComputeSpeedMetricScoreFromVehicle`, com os dados do carro, as peças e as marchas. Nada mais entra nela.

### O número

```math
\text{Speed Metric} = v_{max} + \frac{1000}{\max(t_{150},\ 1)}
```

`v_max` em km/h e `t_150` em segundos. O resultado é cortado, não arredondado, na segunda casa.

### Um passo da corrida

O jogo repete isto a cada 1/60 de segundo, a partir do carro parado:

```math
F_{motor} = \frac{T \cdot i_g \cdot i_f}{r}
```

```math
F_{ar} = \text{0,645} \cdot C_d \cdot A \cdot (v - 1)^2
```

```math
F_{rol} = m \cdot \min\left(\text{9,8} \cdot (v - 1),\ \text{0,0098} \cdot c_{rr}\right)
```

```math
a = \frac{F_{motor} - F_{ar} - F_{rol}}{m} \qquad v \leftarrow v + a \cdot \Delta t
```

```math
n = \text{9,5493} \cdot \frac{v}{r} \cdot i_g \cdot i_f
```

- **T** é o torque nas rodas em N·m, `i_g` a marcha e `i_f` a relação final.
- **0,645** é metade da densidade do ar que o jogo usa, 1,29 kg/m³.
- **A** é a área frontal: largura × (altura − vão livre do solo).
- **m** é o peso do carro mais 100 kg.
- **c_rr** é a média do coeficiente de rolamento dos pneus da frente e de trás.
- **n** é a rotação. Ela nunca fica abaixo de 793 rpm.

A marcha termina 200 rpm antes do limite de giro, ou quando a aceleração cai abaixo de 0,01 m/s². A velocidade máxima é a maior que o carro alcança.

O raio **r** é o do pneu de trás, em metros, com largura L em mm, perfil P em % e aro R em polegadas:

```math
r = \frac{1}{100} \cdot \left(\frac{L \cdot P}{1000} + \frac{\text{2,54} \cdot R}{2}\right)
```

### O torque nas rodas

```math
T = \text{9,8} \cdot T_{max} \cdot c(n) \cdot k_{adm} \cdot k_{esc} \cdot \eta_{cambio} \cdot \eta_{carr}
```

`T_max` é o torque máximo do motor em kgf·m, `c(n)` é a curva dele (um ponto a cada 400 rpm), e os quatro fatores vêm da admissão, do escape, do câmbio e da carroceria.

### As trocas

```math
t_{troca} = \frac{4 \cdot (t_{cambio} + \text{0,05})}{k_{embr}}
```

### Os valores de cada peça

| Nível | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Tempo do câmbio (s) | 0,30 | 0,26 | 0,22 | 0,18 | 0,14 | 0,10 |
| Força da embreagem | 1,0 | 1,2 | 1,4 | 1,6 | 1,8 | 2,0 |
| Troca completa (s) | 1,40 | 1,03 | 0,77 | 0,57 | 0,42 | 0,30 |
| Rendimento do câmbio | 1,00 | 1,01 | 1,02 | 1,03 | 1,04 | 1,05 |
| Rendimento da carroceria | 1,00 | 1,01 | 1,02 | 1,03 | 1,04 | 1,05 |
| Arrasto (× Cd) | 1,00 | 0,95 | 0,90 | 0,85 | 0,80 | 0,75 |
| Rolamento do pneu | 10 | 9 | 8 | 7,5 | 7 | 6,5 |

Os valores de admissão e escape estão em [Motor, turbo e nitro](motor-e-turbo.md#fórmulas-e-análise-do-código).

### O peso

Cada peça troca o peso da original pelo dela:

| Nível | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Carroceria, parte fixa (kg) | 0 | +3 | +3 | +20 | +20 | +20 |
| Carroceria, parte do peso do carro | 0% | 0% | −5% | −5% | −4% | −15% |
| Suspensão, parte do peso do carro | 2,4% | 2,2% | 2,2% | 2,2% | 2,1% | 2,0% |
| Câmbio (× √torque original) | 15 | 15 | 17 | 17 | 17 | 15 |
| Embreagem (× √torque original) | 2,5 | 3,0 | 3,5 | 4,0 | 4,5 | 5,0 |

Motor, escape, admissão e freios são pesados pelo tamanho: cilindrada, comprimento do carro, espessura do tubo, diâmetro do disco. O LSD soma um pouco conforme o torque, e o nitro, 10, 15 ou 20 kg.

### O que a análise mostrou

- **A conta bate com a tela do jogo.** Refizemos a corrida inteira fora do jogo e comparamos com 11 leituras da tela de ajuste, em três carros. As 11 saíram iguais até a segunda casa.
- **A carroceria 4 pesa mais que a 3.** As duas somam 20 kg, mas a 3 tira 5% do peso e a 4 tira 4%. A 4 ainda ganha em arrasto e rendimento.
- **Só a troca de marcha tem tempo morto.** Aderência, turbo e nitro não aparecem em nenhum ponto da função.

---

[Índice](README.md) · Próxima: [Motor, turbo e nitro](motor-e-turbo.md)

# Freios, diferencial e ar

[Índice](README.md) · Anterior: [Suspensão e alinhamento](suspensao.md) · Próxima: [Trânsito](transito.md)

As fórmulas do jogo, com os nomes das funções e os valores de cada peça, estão no fim da página: [Fórmulas e análise do código](#fórmulas-e-análise-do-código).

## Freios

Cada nível de freio tem uma meta: a distância para parar a partir de 100 km/h.

| Nível | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Metros | 35 | 33 | 31 | 29 | 27 | 25 |

O jogo calcula a força para isso, `massa × velocidade² ÷ (2 × distância)`, e manda **de 80 a 87% dela para a frente**, conforme o carro. Quem para o carro continua sendo o pneu: uma força acima da [aderência](aderencia.md) só trava a roda.

- **O equilíbrio dos freios** vai de −10 a 0 em cada eixo e só tira força: 0 é 100%, −10 é 60%.
- **O ABS** segura a roda em 80% do limite do pneu. Ela nunca trava, mas abre mão de um quinto da força.
- **O calor** faz os discos brilharem e chiarem, e mais nada. O freio não perde força.

## Diferencial autoblocante (LSD)

Um diferencial aberto dá o mesmo torque às duas rodas, então a que tem menos aderência limita as duas. O LSD deixa a outra roda receber mais. Com um bloqueio L, ela pode receber até

> **(1 + L) ÷ (1 − L)** vezes o torque da roda mais fraca

![Quantas vezes mais torque a roda com aderência pode receber, conforme o bloqueio](../img/lsd.pt.svg)

- **Ratio** (*Bloqueio* no programa) é o bloqueio com o acelerador no fundo, e **initial torque** (*Pré-carga* no programa) é quanto dele já existe desde o começo.
- **1 way** (1 via) só bloqueia acelerando. **1.5 way** (1,5 via) também bloqueia sem acelerador, pela metade. **2 way** (2 vias) bloqueia por inteiro nos dois.
- **Em carros de tração em duas rodas, initial torque 0 desliga o LSD**, seja qual for o ratio. Use pelo menos 1.

Uma peça de LSD melhor reage mais rápido: de 0,5 s na original para 0,1 s na melhor. **Ela não deixa o bloqueio mais forte.** O jogo tem um multiplicador para isso, mas ele vale 1 em todos os níveis: a força do bloqueio vem só dos ajustes do menu.

## Ar

- **O arrasto** cresce com o quadrado da velocidade. O dobro da velocidade, quatro vezes o arrasto. A peça de carroceria o reduz em até 25%.
- **O downforce** vem só da peça de carroceria, do nível 3 em diante, e é mais forte no 5. Sem ela, todo carro tem uma leve sustentação.
- **Aerofólios, para-choques e saias** são só aparência. Nenhum muda o arrasto nem o downforce.
- **O vácuo** corta até 70% do arrasto e leva o downforce junto: cuidado nas curvas rápidas logo atrás de alguém. O efeito é total até um terço de segundo do carro da frente e acaba a 1 segundo.

## Fórmulas e análise do código

### Freios

`BPFL_SelectedCar::ComputeBrakeTune` calcula a massa que cada eixo precisa parar, e `BPFL_Utility::Compute Stop Force` transforma isso em força:

```math
F_{parar} = m \cdot \frac{v^2}{2 \cdot \max(d,\ 1)}
```

`v` é 27,78 m/s (100 km/h) e `d` a distância da tabela lá em cima. As massas de cada roda, com `m_F` e `m_R` o peso original de cada eixo:

```math
m_{extra} = \text{0,65} \cdot \frac{m_R + 100}{2}
```

```math
m_{frente} = \frac{m_F + 100}{2} + m_{extra} \qquad m_{tras} = \frac{m_R + 100}{2} - m_{extra}
```

0,65 é o `BrakeForceFrontCoef` de todos os carros. O equilíbrio do menu multiplica a força do eixo:

```math
k_{equil} = \text{0,6} + \text{0,4} \cdot \frac{menu + 10}{10}
```

Com o ABS ligado, acima de 2 m/s:

```math
F_{freio} \leq \text{0,8} \cdot F_{max}
```

O freio de mão só age nas rodas de trás, cada uma com a força para parar metade do carro.

### Temperatura dos discos

```math
\Delta T = \frac{E}{C} - \left(T^4 - T_{ar}\right) \cdot k \cdot \max(v,\ 1) \cdot \Delta t
```

`E` é a energia da freada e `C` quanto calor o disco guarda. A temperatura para em 800 °C, ou 1.000 °C no nível 5.

### Diferencial

`UDifferential::Update` procura este bloqueio, com `a` o acelerador:

```math
L_{alvo} = L_0 + a \cdot (L_{max} - L_0) \qquad L_0 = \frac{initial}{20} \cdot L_{max} \qquad L_{max} = \frac{ratio}{10}
```

| Tipo | 1 way | 1,5 way | 2 way |
| :--- | :-: | :-: | :-: |
| Acelerando | a fórmula acima | a fórmula acima | a fórmula acima |
| Sem acelerador | 0 | metade de L_max | L_max |

O bloqueio de agora anda até ele aos poucos:

```math
L \leftarrow L + \frac{\Delta t}{t_{reacao}} \cdot (L_{alvo} - L)
```

| Nível do LSD | 0 | 1 | 2 | 3 |
| :--- | :-: | :-: | :-: | :-: |
| Tempo de reação (s) | 0,50 | 0,50 | 0,25 | 0,10 |
| Multiplicador do bloqueio | 1,0 | 1,0 | 1,0 | 1,0 |

As duas rodas recebem tudo o que aguentam quando

```math
L \cdot (T_{esq} + T_{dir}) \geq |T_{esq} - T_{dir}|
```

e, se não, a que tem mais aderência fica limitada a

```math
T_{alta} = T_{baixa} \cdot \frac{1 + L}{1 - L}
```

### Ar

```math
F_{ar} = \text{0,645} \cdot C_d \cdot k_{carr} \cdot A \cdot (v - 1)^2 \cdot k_{vacuo}
```

```math
F_{down} = -\text{0,645} \cdot (C_{l,carro} + C_{l,carr}) \cdot \text{0,3} \cdot W \cdot L \cdot (v - 1)^2 \cdot k_{vacuo}
```

W e L são a largura e o comprimento do carro. `C_l,carro` é 0,008 em todos.

| Carroceria | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Arrasto (k_carr) | 1,00 | 0,95 | 0,90 | 0,85 | 0,80 | 0,75 |
| Downforce (C_l,carr) | 0 | 0 | 0 | −0,1 | −0,2 | −0,5 |

No BNR34 com a carroceria 5, a 300 km/h, isso dá cerca de 540 kg a mais sobre os pneus.

### Vácuo

`BP_GameVehicle::GetToeEffectCoef` mede a distância até cada carro à frente e fica com o maior efeito. `ToeComponent::ComputeCoef` dá o valor, com `d` em metros e `v` a sua velocidade em m/s, até 100:

```math
e = \min\left(\text{1,02} \cdot \left[1 - \left(\frac{d}{v}\right)^4\right],\ 1\right) \qquad k_{vacuo} = \text{0,92} - \text{0,62} \cdot e
```

Dividir a distância pela velocidade dá o tempo entre os dois carros. Então o vácuo alcança **1 segundo**:

| Tempo até o carro da frente | até 0,37 s | 0,5 s | 0,75 s | 0,9 s | 1 s |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Arrasto e downforce a menos | 70% | 67% | 51% | 30% | 8% |

A 300 km/h, 0,37 segundo são 31 metros. É também só até aí que o ar do radiador cai pela metade.

### O que a análise mostrou

- **Os freios da frente fazem de 80 a 87% da força**, conforme o carro, bem mais que a parte do peso que está ali. Por isso, em uma freada forte, quem chega ao limite são os pneus da frente.
- **Os discos esfriam pela conta errada.** A lei física pede a temperatura do ar à quarta potência, e o jogo esqueceu a potência.
- **A temperatura do disco não volta para a força do freio.** Ela só é lida pelo brilho e pelo som.
- **O multiplicador do bloqueio existe e vale 1 em todos os níveis.** Outra coluna da tabela vai de 0,2 a 1,0, mas não é ela que entra nesta conta.
- **O vácuo é forte**: 70% a menos de arrasto, contra 25% da melhor carroceria.

---

[Índice](README.md) · Anterior: [Suspensão e alinhamento](suspensao.md) · Próxima: [Trânsito](transito.md)

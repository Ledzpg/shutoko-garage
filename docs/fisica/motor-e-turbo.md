# Motor, turbo e nitro

[Índice](README.md) · Anterior: [Speed Metric](speed-metric.md) · Próxima: [Aderência](aderencia.md)

As fórmulas do jogo, com os nomes das funções e os valores de cada peça, estão no fim da página: [Fórmulas e análise do código](#fórmulas-e-análise-do-código).

Cada nível de motor tem uma curva de torque nos arquivos do jogo, com o turbo cheio. O jogo tira dela uma segunda curva, sem pressão, dividindo o torque por (1 + pressão máxima). O que chega às rodas é uma mistura das duas, e quanto mais pressão, mais entra da curva cheia:

> **parte da curva cheia = (1 + pressão de agora) ÷ (1 + pressão máxima)**

Nos motores sem turbo as duas curvas são iguais.

![Torque do Skyline GT-R: com pressão total, e o que a turbina sustenta em cada rotação](../img/torque.pt.svg)

As peças multiplicam essas curvas. Admissão e escape têm dois valores cada: um maior, quando o nível deles combina com o do motor, e um menor, quando não combina. O melhor escape, por exemplo, dá +15% com motor 8 ou 9, e +12% com qualquer outro.

A potência é só outro jeito de ler a mesma curva: `potência (cv) = torque (kgf·m) × rpm ÷ 716,2`.

## O turbo

A turbina é uma roda que leva tempo para acelerar. A cada passo o escape a empurra, o atrito dela a segura, e

> **pressão = 1,5 × 10⁻¹⁰ × (velocidade da turbina)²**

até o limite da válvula de alívio. Por causa do quadrado, uma turbina na metade da velocidade dá só um quarto da pressão. É isso o turbo lag.

![Pressão do turbo ao longo do tempo depois da largada](../img/turbo.pt.svg)

- **Motores melhores têm a turbina mais solta.** O atrito dela é 0,03 até o nível 4 do motor, 0,025 no 5 e no 6, e 0,02 do 7 em diante.
- **Admissão e escape a enchem mais cedo.** Eles multiplicam a aceleração dela pela raiz quadrada do seu valor.
- **A pressão é zero durante a troca de marcha**, então um acerto com menos trocas mantém o turbo vivo.
- **O anti-lag** só existe no nível 9 do motor e só age com o acelerador quase fechado e o motor acima de certa rotação, cerca de 2.400 rpm no Skyline GT-R. Ele não deixa a turbina parar, o que ajuda na saída de curva e na largada.

## A largada das batalhas

As batalhas começam com o carro andando. O jogo o coloca na pista a 60 km/h e conta 3 segundos. Durante a contagem quem dirige é o piloto automático, com o acelerador quase fechado. Quando aparece o GO, o carro está a cerca de 59 km/h e o turbo está vazio. Só o motor nível 9 já sai com alguma pressão, por causa do anti-lag: cerca de 0,15 bar no Skyline GT-R, e mais em carros que chegam ao GO com a rotação mais alta.

**Há um empurrão para quem acelera na hora certa.** Se você *começar* a acelerar nos primeiros 0,2 segundo depois do GO, ganha 5,4 km/h na hora e 1.000 CP. O que conta é o momento em que o acelerador sai do zero. Quem já vinha com ele apertado durante a contagem não ganha: solte e aperte de novo no GO. Alguns rivais também sabem fazer isso.

## Nitro

O nitro multiplica o torque por 1,5 enquanto está aberto. As três garrafas duram 15, 30 e 45 segundos e pesam 10, 15 e 20 kg. Ele não conta para o Speed Metric.

## Calor

Níveis altos de motor esquentam mais o óleo e a água, e a admissão os esfria de volta. Andar colado no vácuo de alguém corta pela metade o ar do radiador. Quando uma luz de aviso acende, o motor entra em modo de proteção: o torque e o limite de giro caem para 70%, e a pressão máxima do turbo cai pela metade.

## Fórmulas e análise do código

A curva do motor é montada em `BPFL_SelectedCar::Compute Engine Tune`. Durante a corrida quem faz a conta é `UPowerUnit::Update`, e o turbo recebe seus valores em `SetTurboParameter`.

### Pressão máxima e torque

```math
B = \frac{T_{max}}{9 \cdot V} - 1
```

`B` é a pressão máxima em bar, `T_max` o torque máximo em kgf·m e `V` a cilindrada em litros. Nos motores rotativos a cilindrada conta 1,5 vez. O jogo tem uma tabela com a pressão de cada motor (`MaxBoostNum`), mas não a usa: o que vale é esta conta.

O torque com a pressão `p` de cada momento:

```math
T = T_{cheia} \cdot \left[\,e + (1 - e) \cdot (1 + p) \cdot e\,\right] \qquad e = \frac{1}{1 + B}
```

`T_cheia` é o torque da curva cheia. Com a turbina vazia, o BNR34 original faz 82% dele, e com todas as peças no máximo, 65%.

### A turbina

```math
\frac{d\omega}{dt} = \frac{D - k_d \cdot \omega}{\text{0,02}}
```

```math
D = \frac{n_s \cdot a \cdot (4 - w) \cdot s}{8} \qquad n_s = \max\left(7000 \cdot \frac{n}{n_{max}},\ 1000\right) \qquad s = \max\left(\sqrt{b_{adm} \cdot b_{esc}},\ 1\right)
```

```math
p = \min\left(\text{1,5} \cdot 10^{-10} \cdot \omega^2 \cdot a - \text{0,8} \cdot (1 - a),\ B\right)
```

- **ω** é a velocidade da turbina, **a** o acelerador (0 a 1), **n** a rotação do motor.
- **w** é a válvula de alívio. Ela abre 1 por segundo, até 4, enquanto a pressão passa do máximo, e fecha 2 por segundo quando está abaixo.
- **k_d** é o atrito da turbina, conforme o nível do motor.
- **s** vem dos valores de enchimento da admissão e do escape.

| Nível do motor | 0–4 | 5–6 | 7–9 |
| :--- | :-: | :-: | :-: |
| Atrito da turbina | 0,030 | 0,025 | 0,020 |

O anti-lag do motor 9 troca o empurrão por este, com o acelerador abaixo de 10%:

```math
D = \text{0,2} \cdot n_s \qquad (a < \text{0,1},\ \ n_s > 1500)
```

### Admissão e escape

O primeiro valor vale quando o nível do motor está na faixa que combina. O segundo, fora dela.

| Escape | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Torque, combinando | 1,00 | 1,02 | 1,04 | 1,06 | 1,08 | 1,10 | 1,15 |
| Torque, sem combinar | 1,000 | 1,014 | 1,028 | 1,050 | 1,070 | 1,090 | 1,120 |
| Enchimento do turbo | 1,0 | 1,1 | 1,2 | 1,3 | 1,4 | 1,5 | 1,6 |
| Combina com motor | – | 0–2 | 3–4 | 5–6 | 6–7 | 8–9 | 8–9 |

| Admissão | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Torque, combinando | 1,000 | 1,015 | 1,030 | 1,045 | 1,060 | 1,080 | 1,125 |
| Torque, sem combinar | 1,0000 | 1,0105 | 1,0210 | 1,0350 | 1,0500 | 1,0700 | 1,0900 |
| Enchimento do turbo | 1,00 | 1,04 | 1,08 | 1,12 | 1,16 | 1,20 | 1,25 |
| Combina com motor | – | 0–2 | 2–3 | 4–5 | 6–7 | 8–9 | 8–9 |

Fora da faixa, o enchimento cai na mesma proporção do torque.

### Potência

```math
P = \frac{T \cdot n}{\text{716,2}}
```

Com T em kgf·m e n em rpm, o resultado sai em cv.

### Calor

```math
q = 1 + c_{motor} - c_{adm}
```

`q` multiplica o calor que o motor joga na água e no óleo.

| Nível do motor | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Aquece | 0 | 0,05 | 0,10 | 0,15 | 0,20 | 0,25 | 0,30 | 0,35 | 0,40 | 0,50 |

| Nível da admissão | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Esfria | 0 | 0,20 | 0,25 | 0,35 | 0,45 | 0,55 | 0,60 |

São 6,5 kg de água e 4 kg de óleo. O ar que esfria cresce com a velocidade só até 50 m/s (180 km/h). As faixas de temperatura são 90, 100, 110 e 120 °C para a água. Para o óleo, são 110, 120 e 130 °C sem turbo, e 115, 125 e 135 °C com turbo.

### Largada e nitro

- O empurrão é dado quando o acelerador sai do zero com o tempo de batalha entre 0 e 0,2 s: +150 cm/s no carro e +1.000 CP.
- O nitro gasta 1.000 unidades por segundo de garrafas com 15.000, 30.000 e 45.000.
- No modo de proteção (`bSafeMode`), torque × 0,7, limite de giro × 0,7 e pressão máxima × 0,5.

### O que a análise mostrou

- **O turbo do cálculo bate com o do jogo.** Num BNR34 com motor 9, o jogo mostrou 0,31 bar 0,16 s depois do GO. A conta dá 0,30, sem ajustar nada.
- **A raiz quadrada faz diferença.** Com escape e admissão no máximo, o valor de enchimento é 1,6 × 1,25 = 2, mas a turbina só recebe √2, ou 41% a mais de empurrão.
- **Válvula, freio e nitro não mudam a mistura das curvas.** Só a pressão entra nela.

---

[Índice](README.md) · Anterior: [Speed Metric](speed-metric.md) · Próxima: [Aderência](aderencia.md)

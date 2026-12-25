# Motor, turbo e nitro

[Índice](README.md) · Anterior: [Speed Metric](speed-metric.md) · Próxima: [Aderência](aderencia.md)

Cada carro tem duas curvas de torque nos arquivos do jogo: sem pressão e com pressão total. O que chega às rodas fica entre as duas, conforme a pressão do turbo naquele instante.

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
- **O anti-lag** só existe no nível 9 do motor e só age com o acelerador quase fechado. Ajuda na saída de curva, não na largada.

As batalhas começam com o carro a 59 km/h. Medimos a pressão nesse momento só no Skyline GT-R, então o tempo de largada dos outros carros turbo é uma boa estimativa, não um número exato.

## Nitro

O nitro multiplica o torque por 1,5 enquanto está aberto. As três garrafas duram 15, 30 e 45 segundos e pesam 10, 15 e 20 kg. Ele não conta para o Speed Metric.

## Calor

Níveis altos de motor esquentam mais o óleo e a água, e a admissão os esfria de volta. Andar no vácuo de alguém corta pela metade o ar do radiador. Quando uma luz de aviso acende, o motor entra em modo de proteção.

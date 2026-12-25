# Motor, turbo e nitro

[Índice](README.md) · Anterior: [Speed Metric](speed-metric.md) · Próxima: [Aderência](aderencia.md)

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
- **O anti-lag** só existe no nível 9 do motor e só age com o acelerador quase fechado e o motor acima de 1.500 rpm. Ele não deixa a turbina parar, o que ajuda na saída de curva e na largada.

## A largada das batalhas

As batalhas começam com o carro andando. O jogo o coloca na pista a 60 km/h e conta 3 segundos. Durante a contagem quem dirige é o piloto automático, com o acelerador quase fechado. Quando aparece o GO, o carro está a cerca de 59 km/h e o turbo está vazio. Só o motor nível 9 já sai com alguma pressão, por causa do anti-lag: cerca de 0,15 bar no Skyline GT-R, e mais em carros que chegam ao GO com a rotação mais alta.

**Há um empurrão para quem acelera na hora certa.** Se você *começar* a acelerar nos primeiros 0,2 segundo depois do GO, ganha 5,4 km/h na hora e 1.000 CP. O que conta é o momento em que o acelerador sai do zero. Quem já vinha com ele apertado durante a contagem não ganha: solte e aperte de novo no GO. Alguns rivais também sabem fazer isso.

## Nitro

O nitro multiplica o torque por 1,5 enquanto está aberto. As três garrafas duram 15, 30 e 45 segundos e pesam 10, 15 e 20 kg. Ele não conta para o Speed Metric.

## Calor

Níveis altos de motor esquentam mais o óleo e a água, e a admissão os esfria de volta. Andar no vácuo de alguém corta pela metade o ar do radiador. Quando uma luz de aviso acende, o motor entra em modo de proteção: o torque e o limite de giro caem para 70%, e a pressão máxima do turbo cai pela metade.

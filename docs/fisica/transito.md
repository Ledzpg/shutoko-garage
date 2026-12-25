# Trânsito

[Índice](README.md) · Anterior: [Freios, diferencial e ar](freios-diferencial-aero.md) · Próxima: [O que não faz nada](o-que-nao-faz-nada.md)

O jogo não enche a pista inteira de carros. Ele mantém só alguns em volta de você: cria uns à frente e apaga os que ficam para trás.

## Onde eles aparecem

| | Distância até você |
| :--- | :--- |
| Aparecem | 350 m à frente (490 m no Wangan e na Yokohane) |
| Somem | 380 m (532 m no Wangan e na Yokohane) |

Se você anda mais devagar que o trânsito, eles passam a nascer atrás de você e o ultrapassam.

## Quantos são

O número depende do lugar e do dia da semana **do jogo**. Vale para os carros no seu sentido:

| Lugar | Seg, qua | Ter, qui | Sex | Sáb, dom |
| :--- | :---: | :---: | :---: | :---: |
| C1, Nova Circular, Yokohane | 7 | 8 | 10 | 6 |
| Wangan | 9 | 10 | 11 | 8 |
| Ligações entre Wangan e Yokohane | 6 | 6 | 6 | 6 |

Na contramão são sempre 2. **Sexta é o dia mais cheio, e o fim de semana o mais vazio.** Uma habilidade de piloto também tira carros da pista.

Na dificuldade Hard há menos: 5, 5, 6 e 4 no C1, na Nova Circular e na Yokohane, 4 nas ligações e 1 na contramão. O Wangan continua igual.

A maioria são carros comuns. Há limites por tipo, em geral 1 ou 2 esportivos e 1 ou 2 caminhões. No fim de semana, no Wangan e na Yokohane, os caminhões podem vir em comboio de 3.

## A que distância um do outro

O jogo espalha os carros assim:

> **distância entre carros = 2 × distância em que aparecem ÷ quantidade**

| Lugar | Seg, qua | Ter, qui | Sex | Sáb, dom |
| :--- | :---: | :---: | :---: | :---: |
| C1, Nova Circular | 100 m | 88 m | 70 m | 117 m |
| Wangan | 109 m | 98 m | 89 m | 123 m |
| Yokohane | 140 m | 123 m | 98 m | 163 m |

É uma média. O jogo a transforma em tempo de espera até criar o próximo carro, com um mínimo de 1 segundo.

## Velocidade e faixa

Todos andam a **60 km/h**. Na dificuldade Hard, durante uma batalha, a velocidade é 90 km/h. Um carro que fecha o caminho de um rival em batalha pode acelerar mais 20 km/h por 10 segundos.

A faixa é sorteada quando o carro nasce, e **ele fica nela**. O carro comum usa a mesma inteligência dos rivais, mas, fora de batalha, a regra dela só permite uma opção: o centro da faixa atual. Se houver um carro mais lento à frente, ele freia em vez de ultrapassar.

A exceção é quando a pista muda. Se a faixa dele acaba, ele passa para a mais próxima que sobrou.

**A buzina não funciona.** O jogo tem uma regra para o carro sair da frente quando alguém buzina, e o botão está na lista de controles. Só que nenhuma parte do jogo usa esse botão, então a regra nunca é acionada.

## Congestionamento

**Os congestionamentos estão desligados.** O jogo tem os trechos e a tabela prontos, mas a função que escolheria os trechos do dia só limpa a lista. A função que colocaria um trecho nela existe, e nenhuma parte do jogo a chama.

Se estivessem ligados, funcionariam assim: nesses trechos o jogo trocaria a tabela por outra, com até **23 carros** no seu sentido. No Wangan e na Yokohane eles também apareceriam mais longe, a 525 m. A distância entre eles cairia para cerca de 30 m no C1 e 46 m no Wangan.

O mapa tem oito desses trechos:

| Lugar | Comprimento |
| :--- | :--- |
| C1, um em cada sentido | 2,1 e 2,2 km |
| Nova Circular | 1,8 km |
| Wangan | 5,7, 5,8 e 8 km |
| Yokohane, um em cada sentido | 7,9 e 8 km |

Os carros continuariam a 60 km/h; só a quantidade mudaria.

## Quanto tempo você tem

Imagine passar um carro na faixa ao lado e encontrar outro na sua. O tempo para trocar de faixa é o espaço livre dividido pela diferença de velocidade:

> **tempo = (distância entre carros − 10 m) ÷ (sua velocidade − 60 km/h)**

Os 10 m são o comprimento de dois carros.

| Sua velocidade | C1 na sexta (70 m) | Wangan na sexta (89 m) |
| :--- | :---: | :---: |
| 150 km/h | 2,4 s | 3,2 s |
| 200 km/h | 1,5 s | 2,0 s |
| 250 km/h | 1,1 s | 1,5 s |
| 300 km/h | 0,9 s | 1,2 s |

É por isso que a aderência conta tanto no trânsito: **o que limita o desvio é o pneu e o peso do carro**, bem mais do que as molas ou as barras estabilizadoras. Usamos esses números para escolher os ajustes C1 e Wangan do programa.

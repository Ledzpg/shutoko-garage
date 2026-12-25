# Freios, diferencial e ar

[Índice](README.md) · Anterior: [Suspensão e alinhamento](suspensao.md) · Próxima: [Trânsito](transito.md)

## Freios

Cada nível de freio tem uma meta: a distância para parar a partir de 100 km/h.

| Nível | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Metros | 35 | 33 | 31 | 29 | 27 | 25 |

O jogo calcula a força para isso, `massa × velocidade² ÷ (2 × distância)`, e a divide entre os eixos. Quem para o carro continua sendo o pneu: uma força acima da [aderência](aderencia.md) só trava a roda.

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
- **O vácuo** diminui o arrasto e leva o downforce junto: cuidado nas curvas rápidas logo atrás de alguém.

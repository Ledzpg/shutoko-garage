# O que não faz nada

[Índice](README.md) · Anterior: [Trânsito](transito.md) · Próxima: [Como funciona a busca de marchas](otimizador.md)

Alguns valores ficam guardados no save, mas o jogo nunca os usa na física.

| Ajuste | O que acontece |
| :--- | :--- |
| Força do controle de tração | É gravada e nunca lida. Só o TCS ON/OFF conta. |
| Valor de downforce | Ignorado. O downforce vem da peça de carroceria. |
| Largura do pneu entre os ajustes | Ignorada. É uma segunda cópia, sem uso: o que conta é a medida do pneu montado no carro. |
| Pneu esticado ("Tire width" na tela de alinhamento) | Só aparência. Na pista o jogo usa zero no lugar desse valor. |
| Divisão de torque nos Lancer Evolution | Ignorada. O ACD parte sempre de 50:50. |
| Aerofólios, para-choques, saias | Só aparência. |
| Buzina | O botão existe, e nada no jogo o usa. |
| Freios quentes | Brilham e chiam, e não perdem força. |
| AYC e S-AYC | O sistema inteiro está no código do jogo, mas nada o liga. O CP9A está marcado com AYC e o CZ4A com S-AYC, e o jogo nunca lê essa marca: a traseira deles usa o LSD comum. O ACD, o diferencial central dos dois, funciona. |

## Deslizes no código do jogo

Encontramos estes durante a leitura. Pesam pouco ao dirigir, mas explicam alguns resultados estranhos.

- **A mola traseira lê o coeficiente da dianteira.** Nenhum carro hoje tem valores diferentes para as duas, então na prática nada muda.
- **Os discos de freio esfriam por uma fórmula errada.** Falta elevar a temperatura do ar à quarta potência. Só muda quanto tempo eles brilham.
- **Carros de tração em duas rodas ficam sem LSD com initial torque 0**, seja qual for o ratio.

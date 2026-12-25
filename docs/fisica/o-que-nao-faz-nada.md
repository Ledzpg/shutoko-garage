# O que não faz nada

[Índice](README.md) · Anterior: [Freios, diferencial e ar](freios-diferencial-aero.md) · Próxima: [Como funciona a busca de marchas](otimizador.md)

Alguns valores ficam guardados no save, mas o jogo nunca os usa na física.

| Ajuste | O que acontece |
| :--- | :--- |
| Força do controle de tração | É gravada e nunca lida. Só o TCS ON/OFF conta. |
| Valor de downforce | Ignorado. O downforce vem da peça de carroceria. |
| Largura do pneu como ajuste | Ignorada. A largura que conta é a da própria roda. |
| Aerofólios, para-choques, saias | Só aparência. |
| Freios quentes | Brilham e chiam, e não perdem força. |
| Convergência | Gira a roda na tela. Não achamos efeito direto na força do pneu. |
| AYC e S-AYC | O sistema inteiro está no código do jogo, mas nada o liga. |

## Deslizes no código do jogo

Encontramos estes durante a leitura. Pesam pouco ao dirigir, mas explicam alguns resultados estranhos.

- **O desgaste do pneu traseiro usa o composto da frente.** Com Soft na frente e Hard atrás, a traseira perde aderência pela regra do Soft durante a corrida.
- **A mola traseira lê o coeficiente da dianteira.** Nenhum carro hoje tem valores diferentes para as duas, então na prática nada muda.
- **Os discos de freio esfriam por uma fórmula errada.** Falta elevar a temperatura do ar à quarta potência. Só muda quanto tempo eles brilham.
- **Carros de tração em duas rodas ficam sem LSD com initial torque 0**, seja qual for o ratio.

# Manual

[English](manual.md) · [Voltar ao início](../README.pt-BR.md)

## Garagem

Seus carros ficam à esquerda, com o Speed Metric de cada um. Clique em um para abrir; os números do topo acompanham tudo o que você muda. **Ctrl+Z** desfaz, um passo por vez.

- **Marchas.** Cada marcha com a sua velocidade. A parte grossa da barra é a faixa que o jogo recomenda; um valor fora dela muda de cor. A busca das melhores marchas tem dois objetivos: *Equilibrado* e *Maior Speed Metric*. A relação e a velocidade sugeridas para cada marcha aparecem ao lado das atuais, e em linha tracejada no gráfico, antes de qualquer mudança. [Como funciona](fisica/otimizador.md).
- **Suspensão**, **diferencial e freios**, **pneus.** Os mesmos números e limites dos menus do jogo. Um sintoma, como sair de frente ao frear, vira sugestões do que mudar. Os perfis C1 e Wangan preenchem um ponto de partida para o carro, ou guardam o seu.
- **Peças.** O nível de cada peça, com dois números de potência e torque: *Garagem do jogo*, o que o jogo mostra, que conta com o turbo sempre cheio, e *Acelerando do zero*, uma estimativa com o acelerador no fundo, contando o tempo que o turbo leva para encher. As linhas desenham o segundo. Branco é a 1ª marcha, cinza é a 2ª, e tracejado é a 1ª como está no save. Aponte para o gráfico para ver a pressão do turbo em cada rotação.
- **Visual.** Cores de fábrica e personalizadas, metálico e fosco. O editor de placa segue as regras do jogo para cada tipo de carro e região, e **Corrigir a placa** conserta uma que o jogo recusaria.
  - **Neon.** Os 15 tipos do jogo, descritos em palavras e animados no desenho como no jogo, e as 17 cores. Com a caixa marcada, vale o mesmo na frente, nas laterais e na traseira; sem ela, cada lugar tem o seu. Dois dos tipos (5 e 11) escolhem as cores sozinhos.
  - **Copiar para outros carros.** Leva a cor, as rodas, o neon e os adesivos deste carro para outros da garagem; você escolhe o que vai e para quais. Aro e pneu vão para o tamanho mais próximo que cada carro aceita. O que não dá para copiar aparece numa lista no fim: rodas originais só existem para o próprio carro, carros de rivais não aceitam cor personalizada, alguns adesivos não são aceitos em todas as montadoras, e os vinis do aerofólio ficam, porque cada carro tem o seu. Um Ctrl+Z desfaz em todos os carros.

**Opções do carro** tem quilometragem, troca de chassi, motor e aura, presets para exportar e importar, e a remoção do carro.

## Carros do jogo

Todos os 150 carros, com busca. Pela ficha dá para adicionar o carro à garagem, já com a cor escolhida.

## Oponentes

*Exigentes* lista os 43 que só aceitam certos carros. Cada página mostra o requisito, onde e quando o oponente aparece, o seu histórico e os seus carros:

- **Pronto para a batalha:** atende ao requisito.
- **Ajustar este carro:** muda só o que falta, como a região da placa ou o neon. Ctrl+Z desfaz.
- **Logos nas laterais:** para o oponente que pede 20 vinis, escolha um desenho e o programa alinha logos de equipes e oponentes que você já venceu neste save, no menor tamanho (10%). Dá para escolher quais entram e colocar de cabeça para baixo. A carroceria comporta 40 vinis.
- **Adicionar o carro certo:** para requisitos que nenhum ajuste resolve, como um modelo ou uma tração. O carro entra com as melhores peças que o oponente aceita.

Os oponentes também têm um limite de Speed Metric, mas o jogo só o cobra no modo **MASTER-TUNE**. Ligue **Considerar o limite** para que ele conte; o ajuste então baixa o nível do motor e muda a relação final.

No neon e nos adesivos INFINITY e DESIRE, o texto em inglês do jogo diz o contrário do que ele confere. O programa segue o que o jogo confere, que bate com o texto em japonês.

## Jogador e Desbloqueios

CP, BP, vagas da garagem, quilometragem, vitórias, derrotas, empates, sequência de vitórias e dia. Os desbloqueios só acrescentam; nada do que você tem é retirado.

## Salvar

**Revisar e salvar** lista as mudanças e grava. O jogo precisa estar fechado. Antes de cada gravação uma cópia vai para `%LOCALAPPDATA%\TokyoXtremeRacer\Saved\SaveGamesBackup`, e **Mais > Restaurar uma cópia** traz uma de volta.

Se o jogo gravar o save com o programa aberto, ele pergunta o que fazer antes de substituir qualquer coisa.

## Rodar a partir do código

Você precisa do Windows e do [Python 3](https://www.python.org/downloads/).

1. Baixe o código e descompacte.
2. Pegue o `uesave.exe` **0.6.2** nas [versões do uesave](https://github.com/trumank/uesave/releases/tag/v0.6.2) (arquivo `uesave_cli-x86_64-pc-windows-msvc.zip`) e coloque em uma pasta chamada `bin`, dentro do projeto. As versões mais novas gravam em outro formato e não funcionam.
3. Abra o `Abrir Shutoko Garage.bat`. Na primeira vez, ele instala as duas bibliotecas necessárias, `customtkinter` e `pillow`.

Para gerar o programa em um arquivo só: `pip install pyinstaller` e depois `python ferramentas/gerar_exe.py`.

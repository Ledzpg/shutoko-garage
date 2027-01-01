# Manual

[English](manual.md) · [Voltar ao início](../README.pt-BR.md)

## Garagem

Seus carros ficam à esquerda, com o Speed Metric de cada um. Clique em um para abrir; os números do topo acompanham tudo o que você muda. **Ctrl+Z** desfaz, um passo por vez, e **Ctrl+Y** refaz.

Para mudar a ordem dos carros, arraste um deles para cima ou para baixo na lista, use **Alt+↑** e **Alt+↓**, ou abra **Ordem**, que também ordena por fabricante, nome ou Speed Metric. Depois que você salva, o jogo mostra os carros na mesma ordem. Ele se guia pelo número de cada carro, então os números são redistribuídos; nada mais nos carros muda.

- **Marchas.** Cada marcha com a sua velocidade. A parte grossa da barra é a faixa que o jogo recomenda; um valor fora dela muda de cor. A busca das melhores marchas usa as peças que estão no carro e tem dois objetivos: *Equilibrado*, para o mapa inteiro, e *Maior Speed Metric*. A relação e a velocidade sugeridas para cada marcha aparecem ao lado das atuais, e em linha tracejada no gráfico, antes de qualquer mudança; **Fechar** sai da sugestão e mantém as suas marchas. **Desfazer** e **Refazer**, acima da 1ª, percorrem o que você mudou desde que abriu o programa. [Como funciona](fisica/otimizador.md).
- **Suspensão**, **diferencial e freios.** Os mesmos números e limites dos menus do jogo. O quadro *O que o carro está fazendo?* transforma um sintoma, como sair de frente na entrada da curva, em sugestões do que mudar. Se você não quer mexer valor por valor, há perfis prontos:
  - **C1** e **Wangan** vêm de uma simulação nas pistas do jogo, com as curvas, as subidas e o [trânsito](fisica/transito.md) de lá. O ajuste depende das peças que o carro tem agora, então aperte de novo quando instalar peças melhores. Com câmbio nível 1 ou melhor, as marchas também mudam: o programa simula uma batalha com as peças instaladas, o que leva alguns segundos. Elas são as mesmas nos dois perfis e servem para o mapa inteiro, com arrancada rápida no começo da batalha e velocidade final para o Wangan. Esses ajustes ainda não foram testados dentro do jogo.
  - **Os seus** ficam guardados para todos os carros daquele modelo.
  - **grey** carrega os valores de suspensão, diferencial, freios e alinhamento, incluindo o offset das rodas, do [guia de grey](https://steamcommunity.com/sharedfiles/filedetails/?id=3576069208) no Steam, para os carros que ele cobre. Alguns têm meio ponto, como −2,5, que o menu do jogo não permite definir.
- **Pneus.** O composto é um só para as quatro rodas, como no jogo. A tela mostra quantos km cada composto dura no C1 e no Wangan até começar a perder aderência, com as peças do carro. [Como o pneu gasta](fisica/aderencia.md#desgaste).
- **Peças.** O nível de cada peça, com dois números de potência e torque: *Garagem do jogo*, o que o jogo mostra, que conta com o turbo sempre cheio, e *Acelerando do zero*, o que o motor entrega com o acelerador no fundo, contando o tempo que o turbo leva para encher. As linhas desenham o segundo. Branco é a 1ª marcha, cinza é a 2ª, e tracejado é a 1ª como está no save. Aponte para o gráfico para ver a pressão do turbo em cada rotação.
- **Visual.** No alto fica o próprio carro, desenhado a partir do modelo 3D do jogo, dos dois lados, de frente, de trás e de cima, com a pintura, as rodas, as peças da carroceria e os adesivos dele. Arraste com o mouse, ou use as setas do teclado, para girar o carro por inteiro e ver desde a altura da pista até bem acima do teto. As imagens do giro são grandes (8 a 35 MB por carro), então o programa baixa as de cada carro na página deste projeto no GitHub, na primeira vez que você abre a aba Visual dele, e guarda até 900 MB. O tamanho aparece embaixo do carro durante o download, e dá para desligar esses downloads no menu **Mais**. Sem internet, o carro continua aparecendo nas cinco vistas fixas. Cores de fábrica e personalizadas, metálico e fosco. O editor de placa segue as regras do jogo para cada tipo de carro e região, e **Corrigir a placa** conserta uma que o jogo recusaria.
  - **Neon.** Os 15 tipos do jogo, descritos em palavras e animados no desenho como no jogo, e as 17 cores. Com a caixa marcada, vale o mesmo na frente, nas laterais e na traseira; sem ela, cada lugar tem o seu. Dois dos tipos (5 e 11) escolhem as cores sozinhos.
  - **Rodas.** Escolha pela imagem, na frente, atrás ou nas duas. Os botões ao lado do modelo mudam o aro, com o carro à vista, e o perfil do pneu acompanha. O aro original do carro aparece em azul.
  - **Logos nas laterais.** Alinha logos das equipes e dos oponentes que você já venceu: 10 ou 20 por lado, ou até 40 de um lado só, esquerdo ou direito, em 1 a 4 fileiras, conforme o espaço do carro. Podem ser os mesmos dos dois lados. A ordem começa na frente do carro em cada lado, então um lado é o espelho do outro. A carroceria comporta 40 vinis, e esse limite é do jogo. Ao abrir pela aba Visual em um carro com aerofólio utilizável, também dá para alternar para **Aerofólio** e colocar uma fileira de logos nele (dentro do limite próprio de 10 vinis, separado dos 40 da carroceria). Clique em um logo no desenho para deixar o lugar vazio, por exemplo para guardar espaço para outro vinil: os logos seguintes avançam para os lugares que sobram. Clique em um lugar vazio para preencher; se não sobrar logo, o último vai para lá. Com os mesmos logos dos dois lados, o outro lado acompanha. Clique com o botão direito em um logo para trocar só ele. Se o carro já tem logos nas laterais, a janela abre com eles no lugar, no mesmo arranjo; quando não estão em um dos arranjos, a aba **Como no carro** mantém cada um onde está. Os logos para escolher aparecem por grupo: equipes, chefes e wanderers. Também dá para ver todos juntos, na ordem em que os donos surgem no jogo, com os wanderers colocados conforme a força. Se você escolher menos logos do que lugares, os outros ficam vazios, a não ser que marque a caixa de repetir os logos.
  - **Adesivos de marcas.** Adesivos de patrocinadores no estilo de tuning dos anos 2000, com as marcas que existem no jogo. O tamanho e a posição são calculados pelas medidas de cada carro, e o desenho mostra tudo em escala; os lugares vêm de uma tabela com o perfil de cada chassi, que mantém os adesivos dentro da porta e do capô. Clique em um adesivo para trocar a marca ou deixar o lugar vazio; o lugar continua contornado, e um clique o preenche de novo.
    - *Portas:* adesivos do mesmo tamanho em L: uma coluna de 5 junto da linha da frente da porta e uma fileira de 4 na parte de baixo, ou só uma das duas. Portas pequenas levam uma linha ou uma coluna a menos, e no caminhão Dyna a fileira fica abaixo da janela. Cada lado pode ter as suas marcas ou repetir as do outro.
    - *Capô:* uma coluna no centro, maior perto do para-brisa, ou duas colunas menores alinhadas com as bordas laterais, com as mesmas marcas nas duas ou não.
    - *Aerofólio:* uma marca grande no centro, fileira de 2 a 5, com as laterais, ou apenas nas laterais, conforme o aerofólio equipado no carro. A janela usa recortes mais nítidos feitos a partir do modelo 3D do jogo. O botão fica desativado, com explicação, quando o aerofólio equipado não aceita vinis no jogo (material sem resposta a decalques) ou é pequeno demais. Os adesivos no aerofólio ainda não foram testados dentro do jogo.
    - *Vidros:* cada carro tem os seus lugares nos vidros laterais e traseiro, até dez. Em poucos carros o próprio jogo coloca dois deles um pouco por cima do outro, e o programa avisa. As fabricantes de peças (BBS, Enkei, RAYS e outras) só existem como adesivo de vidro; na carroceria, o jogo tem as empresas fictícias dele. Não há lugar no para-brisa, e alguns carros de oponentes não têm nenhum.
    - Marcas de uma cor só ficam na cor que você escolher. A primeira é a que mais aparece na sua pintura ou no capô de carbono, há um aviso quando a cor quase não aparece, e **Só mudar a cor** pinta os que já estão no carro. Adesivos de carroceria contam nos 40 vinis da carroceria, os do aerofólio contam nos 10 vinis do aerofólio e os de vidro não contam em nenhum dos dois.
  - **Copiar para outros carros.** Leva a cor, as rodas, o neon, a aura e os adesivos deste carro para outros da garagem; você escolhe o que vai e para quais. Aro e pneu vão para o tamanho mais próximo que cada carro aceita. O que não dá para copiar aparece numa lista no fim: rodas originais só existem para o próprio carro, carros de rivais não aceitam cor personalizada, alguns adesivos não são aceitos em todas as montadoras, e alguns vinis podem não ter um bom lugar no outro carro. Em outro modelo, os vinis são movidos e redimensionados para acompanhar a forma dele. Um Ctrl+Z desfaz em todos os carros.
- **Designs.** Leva o visual de um carro para um arquivo, para compartilhar, e traz os que outras pessoas fizeram. O carro aparece desenhado com todos os vinis, dos dois lados, de frente, de trás e de cima.
  - **Exportar design** grava um arquivo pequeno, `.sgdesign`, com a cor, as rodas, as peças de aparência, o neon, a aura, os vinis e os adesivos. O nome do design e o autor são você quem escolhe. A placa só vai se você pedir, e os acertos, as peças de desempenho e os seus dados nunca vão.
  - **Importar design** mostra o design no seu carro antes de mudar qualquer coisa, e você escolhe o que usar. No mesmo modelo, tudo fica exatamente onde estava. Em outro, o programa move e redimensiona os vinis para acompanhar a forma daquele carro: ele sabe onde ficam a pintura, os vidros, as rodas, as lanternas e a placa de cada modelo, mantém os grupos juntos e deixa de fora, dizendo quantos e por quê, os vinis que não têm um bom lugar ali. O jogo só mostra vinis sobre a pintura, então um vinil de teto fica de fora num carro com teto de carbono, plástico ou tecido. As peças de aparência só vão para o mesmo modelo. As medidas de aro e pneu vêm desmarcadas, porque também mudam a aderência. O que houver no arquivo e não existir no jogo fica de fora, e uma medida de roda que o carro não pode ter volta à original.
  - Vinis que você ainda não desbloqueou apareceram normalmente quando testamos no jogo.
  - O jogo joga cada vinil no carro como um projetor, então um colocado na dianteira estica em um capô inclinado. O programa não põe um vinil em lataria inclinada quando ele já não estava assim no original.

Em alguns carros, como os de rivais, o jogo não deixa mudar as marchas nem os ajustes. O programa avisa e pergunta antes de mudar um deles. Se você seguir em frente, os perfis C1 e Wangan também funcionam neles, desde que o carro tenha pelo menos suspensão ou diferencial nível 1. **Voltar ajustes ao original** devolve a esses carros as marchas, a suspensão, o diferencial, os freios, o motor, as peças e os pneus com que o jogo os entrega; no R35 T-spec, só os ajustes, porque o jogo deixa trocar as peças dele. A pintura, as rodas e os adesivos ficam. Na aba Visual, **Voltar visual ao original** faz o mesmo com a aparência dos carros de rivais: pintura, placa, rodas, medidas dos pneus, freios, altura, cambagem, neon, vinis e adesivos. A placa vem da cópia de segurança mais antiga que tem o carro.

**Opções do carro** é onde você muda a quilometragem, troca o chassi, o motor ou a aura, exporta e importa presets e remove o carro. Um preset só entra inteiro: se faltar algo ou tiver um valor que o jogo não tem, nada muda. Na aura, você escolhe primeiro o tipo e depois a cor, e ela aparece em movimento sobre o desenho do seu carro. O desenho é aproximado: usa as texturas e as cores do jogo, mas o jogo monta o efeito na hora.

## Carros do jogo

Todos os 150 carros, com busca. Pela ficha dá para adicionar o carro à garagem, já com a cor escolhida.

## Oponentes

*Exigentes* lista os 43 que só aceitam certos carros. Um visto marca os que você já venceu. Cada página mostra o requisito, onde e quando o oponente aparece, o seu histórico e os seus carros:

- **Speed Metric do carro:** calculado com a mesma fórmula dos seus carros, a partir das peças, do motor e da relação final que o jogo dá àquele oponente, para você comparar com o seu. No MASTER-TUNE【HARD】 os oponentes têm outras peças, e esse número aparece ao lado.
- **Quando aparece:** um sinal marca o que você já cumpriu. Em contagens, distâncias e tempos, aparece em que ponto está o seu save, como equipes vencidas ou visitas a um estacionamento.
- **Pronto para a batalha:** atende ao requisito.
- **Ajustar este carro:** muda só o que falta, como a região da placa ou o neon. Ctrl+Z desfaz.
- **Logos nas laterais:** para o oponente que pede 20 vinis, a mesma janela da aba Visual, para alinhar logos de equipes e oponentes que você já venceu neste save, no menor tamanho (10%). Dá para escolher quais entram e colocar de cabeça para baixo.
- **Adicionar o carro certo** (ou **Adicionar carro**, quando não há requisito): abre a lista dos carros que podem enfrentar aquele oponente, para você escolher qual criar. Se só um modelo é aceito, vai direto para ele. O carro entra com as melhores peças que o oponente aceita **e que você já liberou nos perks**, e só com os ajustes que essas peças permitem.
  - **Escolher a cor:** as mesmas cores de fábrica e personalizadas das fichas. **Copiar visual de um carro** leva a cor, as rodas, o neon, a aura e os adesivos de um carro que você já tem; você escolhe o carro e o que copiar. O que o oponente pede é colocado depois.

**Exportar PDF**, abaixo das opções da lista, cria uma tabela dos oponentes que você ainda não venceu: o que cada um exige, incluindo o que ainda falta para ele aparecer, o Speed Metric, onde aparece e, quando é o caso, em que dias. Você escolhe quais entram (exigentes, wanderers ou todos), a ordem (por local, por nome ou do menor Speed Metric para o maior) e uma página clara, para imprimir, ou escura, para a tela.

Os nomes dos lugares ficam em inglês, como aparecem no jogo.

Os oponentes também têm um limite de Speed Metric, mas o jogo só o cobra no **MASTER-TUNE【HARD】**, o regulamento escolhido ao começar um NEW GAME+. O programa lê no save se você está nele. Se estiver, os carros acima do limite aparecem em vermelho e um aviso abre quando você escolhe um; o ajuste baixa o nível do motor e muda a relação final. Em qualquer outro save o limite não vale, e **Considerar o limite** serve para contar com ele mesmo assim.

No neon e nos adesivos INFINITY e DESIRE, o texto em inglês do jogo diz o contrário do que ele confere. O programa segue o que o jogo confere, que bate com o texto em japonês.

## Jogador e Desbloqueios

CP, BP, vagas da garagem, quilometragem, vitórias, derrotas, empates, sequência de vitórias e dia. Os desbloqueios só acrescentam; nada do que você tem é retirado.

## Salvar

**Versões novas.** A versão fica abaixo do nome do programa. Ao abrir, ele pergunta ao GitHub se existe uma mais nova e, se existir, mostra um aviso com um botão para a página de download. **Pular esta versão** cala o aviso até a próxima; o texto abaixo do nome continua abrindo a página. Nada sobre você ou o seu save é enviado, e sem internet o programa funciona igual.

**Revisar e salvar** lista as mudanças e grava. O jogo precisa estar fechado. Antes de cada gravação uma cópia vai para `%LOCALAPPDATA%\TokyoXtremeRacer\Saved\SaveGamesBackup`, e **Mais > Restaurar uma cópia** traz uma de volta.

Se o jogo gravar o save com o programa aberto, ele pergunta o que fazer antes de substituir qualquer coisa.

## Rodar a partir do código

Você precisa do Windows e do [Python 3](https://www.python.org/downloads/).

1. Baixe o código e descompacte.
2. Abra o `Abrir Shutoko Garage.bat`. Na primeira vez, ele instala as bibliotecas necessárias: `customtkinter`, `pillow`, `reportlab` e `fonttools`.

O conversor de saves já vem na pasta `bin`: é o [uesave](https://github.com/trumank/uesave/releases/tag/v0.6.2) 0.6.2, de Truman Kilen, sob a licença MIT. Não troque por uma versão mais nova, que grava em outro formato e não funciona.

Para gerar o programa em um arquivo só: `pip install pyinstaller` e depois `python ferramentas/gerar_exe.py`.

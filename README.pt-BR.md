<p align="center"><img src="img/icon.png" width="112" alt=""></p>
<h1 align="center">Shutoko Garage</h1>
<p align="center">Garagem, acerto e editor de save do <b>Tokyo Xtreme Racer 2025</b>, um jogo da série <b>Shutokou Battle</b> (首都高バトル).</p>
<p align="center"><a href="https://github.com/Ledzpg/shutoko-garage/releases/latest"><b>Baixar para Windows</b></a> · <a href="docs/manual.pt-BR.md">Manual</a> · <a href="docs/fisica/README.md">Como funciona a física do jogo</a> · <a href="docs/mapa/README.md">O mapa de Shutoko</a> · <a href="README.md">English</a></p>

![Marchas de um Skyline GT-R, com a velocidade de cada uma, o Speed Metric e o resultado da busca de marchas](docs/img/gears.pt.png)

O Shutoko Garage abre o seu save, mostra os carros como o jogo mostra e calcula o efeito de cada mudança antes de gravar qualquer coisa: Speed Metric (o número de desempenho que o jogo dá a cada carro), velocidade máxima, 0 a 150 km/h, potência e torque.

## O que ele faz

**Acerta os carros.** Marchas, suspensão, alinhamento, diferencial, freios, pneus e peças, dentro dos valores que o jogo aceita. Ele procura as melhores marchas para as peças que você tem, sugere acertos para C1 e Wangan e diz o que mudar quando o carro sai de frente, sai de traseira ou quica.

![Peças de um carro com as curvas de potência e torque das peças instaladas](docs/img/parts.pt.png)

**Cuida do visual.** O carro é desenhado a partir do modelo 3D do jogo, e você o gira com o mouse para ver de qualquer lado. Cores de fábrica e personalizadas, com metálico e fosco, placas conferidas com as regras do próprio jogo, e neon. Quando um carro fica do seu jeito, copie a cor, as rodas, o neon e os adesivos dele para os outros, dentro dos limites de cada um.

![O carro dando a volta completa na aba Visual](docs/img/turn.pt.webp)

![Aba Visual de um Skyline GT-R, com o carro que gira com o mouse, a pintura e as rodas](docs/img/paint.pt.png)

![Neon com tipo e cor, e os botões de logos e de adesivos de marcas](docs/img/neon.pt.png)

**Troca as rodas.** São 62 modelos de 11 marcas, em 296 cores, escolhidos pela imagem. Dá para usar uma roda na frente e outra atrás, mudar o aro e a largura do pneu dentro do que o carro aceita, e voltar às rodas originais quando quiser.

![Rodas dianteiras e traseiras de um Skyline GT-R, com a escolha de modelo, cor e aro, ao lado do editor de placa](docs/img/wheels.pt.png)

**Mostra todos os carros do jogo.** São 150 carros com foto, ficha técnica e curvas de potência e torque originais. Escolha a cor e adicione um deles à garagem.

![Ficha do RX-7 Type RZ com as curvas de potência e torque](docs/img/catalog.pt.png)

**Deixa a garagem na ordem que você quiser.** Arraste os carros na lista ou ordene por fabricante, nome ou Speed Metric. O jogo mostra os carros na mesma ordem.

![Um carro sendo arrastado para o topo da garagem, que depois é ordenada por fabricante](docs/img/order.pt.webp)

**Prepara você para cada oponente.** São 448 oponentes, com onde e quando aparecem. Desses, 43 só aceitam certos carros: o programa mostra quais dos seus servem, ajusta um deles com um clique ou adiciona o carro certo já configurado, abaixo do limite de Speed Metric se você quiser, na cor que você escolher ou com o visual de um carro que você já tem. O Speed Metric do carro do oponente também aparece, para comparar com o seu. Os que você ainda não venceu podem sair em uma tabela em PDF, para imprimir ou ver no celular.

![Página do wanderer Kumamoto License Plate, que só batalha contra carros com placa de Kumamoto](docs/img/opponents.pt.png)

Um deles exige 20 vinis no carro. O programa alinha logos das equipes e dos oponentes que você já venceu, e você escolhe quais entram e quais lugares ficam vazios.

![Vinte logos de equipes vencidas em fileira nas laterais do carro](docs/img/logos.pt.png)

Ele também coloca adesivos de patrocinadores nas portas, no capô, no aerofólio (quando o jogo aceita, com até 10 vinis) e nos vidros, no tamanho certo para cada carro, edita dinheiro, pontos e quilometragem, desbloqueia carros, vinis, adesivos e auras, exporta e importa presets de carros, compartilha o visual completo de um carro em um arquivo de design que se adapta a outros modelos e tem tema claro. Em português do Brasil e inglês.

## Instalação

1. Baixe o `Shutoko.Garage.exe` na [versão mais recente](https://github.com/Ledzpg/shutoko-garage/releases/latest). É um arquivo só, sem nada para instalar.
2. Feche o jogo e abra o programa. Ele encontra o save sozinho.

O Windows pode mostrar uma tela azul, "O Windows protegeu o computador", porque o arquivo não é assinado: clique em **Mais informações** e depois em **Executar assim mesmo**. Se preferir, [rode a partir do código](docs/manual.pt-BR.md#rodar-a-partir-do-código).

## O seu save

- Nada vai para o jogo até você apertar **Revisar e salvar**, que antes lista todas as mudanças.
- A cada gravação, o programa confere se o jogo está fechado, guarda uma cópia com data e hora e lê o arquivo novo de volta para conferir. **Mais > Restaurar uma cópia** volta para qualquer uma delas.
- Os números saem das fórmulas do próprio jogo. Comparamos o Speed Metric com o da tela de tuning do jogo 11 vezes, em três carros, e ele bateu até a segunda casa decimal em todas.
- Os ajustes para oponentes, as placas, as cores, o neon e os adesivos seguem as regras dos arquivos do jogo, mas nem tudo foi experimentado dentro dele. Se algo for recusado, [abra uma issue](https://github.com/Ledzpg/shutoko-garage/issues).

## Extrair e editar as texturas dos carros

Um guia à parte mostra passo a passo como extrair do jogo, em PNG, as pinturas e outras texturas de 81 carros, a maioria de oponentes, e como colocar uma editada de volta como mod: [Como extrair as texturas dos carros](docs/extracting-car-textures.pt-BR.md). Testamos uma pintura editada dentro do jogo, e funcionou. O programa não é necessário para isso. É preciso ter a chave de criptografia do jogo, que o guia não inclui.

## O mapa de Shutoko

[![A C1 remontada, à noite](docs/map/images/01-c1-night-buildings.jpg)](docs/mapa/README.md)

Lemos o mapa inteiro nos arquivos do jogo: pistas, os seis estacionamentos, cenário, texturas, materiais, placas e 11.796 luzes. [A seção do mapa](docs/mapa/README.md) tem as explicações, as tabelas, um modelo 3D das pistas e os programas que extraem e remontam o mapa. A imagem foi desenhada por um programa nosso com esses dados. Não é uma captura do jogo.

## De onde veio

O Shutoko Garage começou como um fork do [txr-use-py](https://github.com/rafliard23/txr-use-py), o editor de save de Muhammad Rafli Ardiansyah (rafliard23). Primeiro o fork passou a aceitar o formato atual do save. Depois vieram um simulador feito com os cálculos do próprio jogo, a busca de marchas, as sugestões de acerto, o catálogo de carros, os oponentes e uma interface toda nova. Ele deixou de ser só um editor de save simples e virou um projeto próprio. O histórico e a licença originais continuam aqui.

## O que tem em cada pasta

| Pasta ou arquivo | O que tem |
| :--- | :--- |
| [`docs`](docs) | [Manual](docs/manual.pt-BR.md), [a física do jogo](docs/fisica/README.md), [o mapa de Shutoko](docs/mapa/README.md) e [o guia das texturas dos carros](docs/extracting-car-textures.pt-BR.md), em português e inglês |
| [`ui`](ui) | As telas do programa |
| [`utils`](utils) | Leitura e gravação do save, cálculos, tabelas de dados do jogo e tradução |
| [`img`](img) | Imagens que o programa mostra: carros, rodas, auras, pintura, logos e adesivos |
| [`bin`](bin) | `uesave.exe`, que converte o save para poder ser lido e gravado |
| [`ferramentas`](ferramentas) | O script que gera o `.exe` |
| [`tests`](tests) | Testes da gravação, dos limites do jogo, dos arquivos importados e da janela: `python -m unittest discover tests` |
| [`licencas`](licencas) | Licenças dos componentes de terceiros |
| [`gui.py`](gui.py) | Abre o programa pelo código-fonte |
| [`Abrir Shutoko Garage.bat`](Abrir%20Shutoko%20Garage.bat) | O mesmo com dois cliques, instalando as bibliotecas que faltarem |

## Créditos

- [rafliard23](https://github.com/rafliard23/txr-use-py), pelo programa original.
- [uesave](https://github.com/trumank/uesave), de Truman Kilen, que lê e grava o save, e [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter), da interface.
- [txr25info](https://ddm999.github.io/txr25info/cars), de ddm999, e a [Tokyo Xtreme Racer Wiki](https://tokyoxtremeracer.fandom.com/), por dados e fotos dos carros.
- [Simple Icons](https://simpleicons.org/), por vários logos de montadoras.

As fotos dos carros, os logos das equipes e dos oponentes, os adesivos das empresas criadas para o jogo e os dados do jogo são © Genki. Os nomes dos carros e os logos de montadoras e de fabricantes de peças pertencem aos donos deles. Este é um projeto de fã, sem ligação com a Genki nem aprovação dela. O código usa a [licença MIT](LICENSE); as outras licenças estão em [licencas](licencas).

# Formato dos arquivos

Para quem quiser ler valores que não estão nas tabelas. O [`extract_models.py`](../map/scripts/extract_models.py) lê modelos, materiais e texturas, e o [`extract_map_data.py`](../map/scripts/extract_map_data.py) lê pistas, posições, luzes e céu. Os dois são exemplos prontos do que está explicado aqui.

Os arquivos são pacotes do Unreal Engine 5 com *unversioned properties*: guardam o número de cada propriedade, não o nome.

## O cabeçalho das propriedades

Vem antes dos valores, em blocos de 2 bytes:

| Bits | Significado |
|---|---|
| 0 a 6 | Quantas propriedades pular |
| 7 | Algum valor deste bloco é zero |
| 8 | Último bloco |
| 9 a 15 | Quantas propriedades vêm em seguida |

Se algum bloco tiver o bit 7 ligado, vem depois do cabeçalho uma máscara, com um bit por propriedade desses blocos. O bit em 1 quer dizer que o valor é zero e **não está gravado**. A máscara ocupa 1 byte para até 8 propriedades, 2 bytes para até 16 e 4 bytes por grupo de 32 acima disso.

As propriedades são contadas da classe mais específica para a mais básica.

## Instâncias de material

Três listas, nesta ordem: números, cores e texturas. Cada uma começa com a quantidade em `int32`. Cada item tem:

1. um cabeçalho, `00 07`, ou `80 07` mais uma máscara;
2. o nome do parâmetro: cabeçalho próprio `00 07`, índice do nome (`int32`), número (`int32`), tipo (1 byte) e índice da camada (`int32`, quase sempre −1);
3. o valor: `float` para números, 4 `float` para cores, `int32` para a referência da textura;
4. um identificador de 16 bytes, que pode ser ignorado.

Uma lista de cores com um só item é muito parecida com uma lista de números. Confira se o quarto valor é 1,0.

## Tabelas de predefinição de luz

Depois do cabeçalho da tabela vem o número de linhas (`int32`). Cada linha tem o nome (índice e número, dois `int32`), o cabeçalho das propriedades, a máscara, se houver, e os valores nesta ordem:

| Tabela | Campos |
|---|---|
| `DT_spLight`, `DT_btmLight` | intensidade, cor (B, G, R, A), alcance, cone interno, cone externo, usa temperatura (1 byte), temperatura |
| `DT_tnLight` | intensidade, cor (B, G, R, A), alcance, largura, altura, ângulo da aba, comprimento da aba, usa temperatura (1 byte), temperatura |

Todos os campos são `int32`, menos a cor (4 bytes) e "usa temperatura".

## Luzes no mapa

Número das principais propriedades em cada componente de luz:

| Propriedade | Foco | Retângulo | Ponto |
|---|---|---|---|
| Cone interno e externo | 0, 1 | | |
| Largura, altura | | 0, 1 | |
| Ângulo e comprimento da aba | | 2, 3 | |
| Unidade da intensidade | 7 | 9 | 5 |
| Alcance | 10 | 12 | 8 |
| Temperatura | 12 | 14 | 10 |
| Distância máxima, transição | 13, 14 | 15, 16 | 11, 12 |
| Usa temperatura | 15 | 17 | 13 |
| Intensidade | 54 | 56 | 52 |
| Cor (B, G, R, A) | 55 | 57 | 53 |
| Posição, rotação | 77, 78 | 79, 80 | 75, 76 |

Unidade: 1 é candela e 2 é lúmen. Esses números valem para esta versão do jogo; uma atualização do motor pode mudá-los. O que o mapa não guarda vem do blueprint da luz.

## Texturas

A maior versão da imagem pode estar fora do `.uasset`: no `.ubulk` ou, nas muito grandes, no `.uptnl`.

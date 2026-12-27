# Estacionamentos (PA)

O mapa tem seis estacionamentos. Cada um é um mapa pequeno, com a própria cópia dos arredores. [`parking_pieces.csv`](../map/data/parking_pieces.csv) traz as peças e [`parking_lights.csv`](../map/data/parking_lights.csv), as luzes.

## Os seis estacionamentos

| Nome | `area` | Peças | Modelos | Luzes | Coordenadas |
|---|---|---|---|---|---|
| Daikoku | `daikoku` | 766 | 287 | 425 | As mesmas da via expressa |
| Tatsumi | `tatsumi` | 213 | 177 | 198 | As mesmas da via expressa |
| Shibaura | `shibaura` | 207 | 185 | 118 | As mesmas da via expressa |
| Heiwajima (inferior) | `heiwa` | 4.277 | 294 | 76 | As mesmas da via expressa |
| Heiwajima (superior) | `heiwaUP` | 395 | 266 | 143 | As mesmas da via expressa |
| Hakozaki | `hakozaki` | 106 | 21 | 142 | **Origem própria** |

**Não carregue um estacionamento por cima da via expressa:** boa parte do cenário é igual nos dois e ficaria em dobro. Para ver um deles sozinho, use `AREA = "daikoku"` no [`rebuild_in_blender.py`](../map/scripts/rebuild_in_blender.py), ou `--area daikoku` no [`render_preview.py`](../map/scripts/render_preview.py). [Como remontar o mapa](remontar.md) explica os dois programas.

### Daikoku

![Daikoku](../map/images/14-daikoku-parking-night.jpg)

O maior, sob as alças do entroncamento, em volta da torre iluminada. 212 peças são carros parados e as rodas deles, descritos em [Árvores e veículos](arvores-e-veiculos.md). As lâmpadas são quase todas brancas, de 6.500 e 7.500 K. 51 das 425 luzes nunca acendem.

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area daikoku --camera -5830 -14070 14 --target -5890 -14005 3 daikoku.jpg
```

### Tatsumi

![Tatsumi](../map/images/15-tatsumi-parking-night.jpg)

Ao lado da via expressa, com vista para a cidade. A maioria das lâmpadas é quente, de 2.800 K. 4 das 198 luzes nunca acendem.

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area tatsumi --camera 5830 4590 34 --target 5880 4650 24 tatsumi.jpg
```

### Shibaura

![Shibaura](../map/images/19-shibaura-parking-night.jpg)

Uma faixa estreita sob a pista elevada. Cerca de metade das luzes é levemente esverdeada (215, 255, 245).

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area shibaura --camera 1090 4625 28 --target 1100 4700 25 shibaura.jpg
```

### Heiwajima (inferior)

![Heiwajima (inferior)](../map/images/20-heiwa-parking-night.jpg)

Uma fileira de vagas entre duas pistas. A maior parte das 4.277 peças são cópias de grama e arbustos. A maioria das lâmpadas é laranja, de 2.500 K.

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area heiwa --camera -150 -1400 34 --target -141 -1470 12 heiwa.jpg
```

### Heiwajima (superior)

![Heiwajima (superior)](../map/images/21-heiwa-upper-parking-night.jpg)

Cerca de 6 m acima do inferior, com um prédio que cruza a via e piso próprio. A maioria das lâmpadas é laranja, de 2.500 K. 2 das 143 luzes nunca acendem.

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area heiwaUP --camera -240 -1300 26 --target -205 -1360 14 heiwaUP.jpg
```

### Hakozaki

![Hakozaki](../map/images/16-hakozaki-parking-night.jpg)

Coberto, com 82 modelos de luminária no teto e luz branca. É o único com origem própria: as coordenadas começam perto de (0, 0) e não dizem onde ele fica na via expressa.

Para desenhar esta vista:

```
python render_preview.py --export C:/shutoko-export --area hakozaki --camera -16 -14 1.7 --target 4 4 1.3 hakozaki.jpg
```

## Entradas e saídas

As pistas de acesso fazem parte da via expressa, em [`segments.csv`](../map/data/segments.csv) e [`lines.csv`](../map/data/lines.csv), com a área "PA entrance or exit":

| Estacionamento | Entrada | Saída |
|---|---|---|
| Daikoku | `DK_inPA_daikoku`, `DN_inPA_daikoku` | `DK_outPA_daikoku`, `DN_outPA_daikoku` |
| Tatsumi | `9N_inPA_tatsumi` | `9N_outPA_tatsumi` |
| Shibaura | `11N_inPA_shibaura` | `11N_outPA_shibaura` |
| Heiwajima (inferior) | `HK1_inPA_heiwa` | `HK1_outPA_heiwa` |
| Heiwajima (superior) | `HN2_inPA_heiwa` | `HN2_outPA_heiwa` |
| Hakozaki | `9K_inPA_hakozaki`, `9N_inPA_hakozaki` | `6K_outPA_hakozaki`, `6N_outPA_hakozaki` |

Outros dois têm pistas de entrada e saída, mas nenhum mapa de estacionamento entre os seis: Daishi (`HK2_inPA_daishi`, `HK2_outPA_daishi`) e Ooi (`WW_inPA_ooi`, `WW_outPA_ooi`). Em Ooi, a entrada leva direto à saída.

## O que ficou de fora

As pessoas, os carros que aparecem nas cenas, 35 manchas de sombra sob os carros de Daikoku, um cubo simples e dois caminhões gravados sem modelo.

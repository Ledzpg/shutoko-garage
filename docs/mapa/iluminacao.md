# Iluminação

![Yokohane sob luzes laranja fortes](../map/images/05-yokohane-night.jpg)

O mapa tem **11.774 luzes**, e o [`lights.csv`](../map/data/lights.csv) traz todas, com os valores finais gravados no mapa. A posição de cada uma foi conferida: metade das luzes de poste está a até 11,2 m do meio da pista, e metade das de túnel a até 6,2 m.

| Classe | Quantidade | Tipo | Onde |
|---|---|---|---|
| `BP_spLight` | 5.496 | Foco (spot) | Postes e fachadas |
| `BP_tnLight` | 3.914 | Retângulo | Teto dos túneis |
| `BP_btmLight` | 1.683 | Foco (spot) | Luzes baixas, ao lado ou embaixo da pista |
| `RectLight` | 400 | Retângulo | Luzes avulsas, postas à mão |
| `PointLight`, `SpotLight` | 114 | Ponto, foco | Luzes avulsas |
| Outras (`_K2`, `_c1G`, `lightup_...`) | 167 | Vários | Conjuntos únicos para um lugar |

## Colunas de [`lights.csv`](../map/data/lights.csv)

| Coluna | Significado |
|---|---|
| `class`, `preset`, `type` | Objeto, predefinição e tipo de luz (`spot`, `rect`, `point`) |
| `x_cm`, `y_cm`, `z_cm`, `pitch`, `yaw`, `roll` | Posição e rotação, como em [`placements.csv`](../map/data/placements.csv). A luz aponta para o próprio +X |
| `intensity`, `unit` | Força. Em candela (cd), menos em 11 luzes, que usam lúmen |
| `r`, `g`, `b` | Cor, de 0 a 255 |
| `temperature_k` | Temperatura de cor. Vazio quer dizer desligada |
| `radius_cm` | Onde a luz acaba (*Attenuation Radius*) |
| `inner_cone_deg`, `outer_cone_deg` | Só foco: meio-ângulos do cone |
| `width_cm`, `height_cm`, `barn_door_...` | Só retângulo: tamanho da lâmpada e das abas laterais |

São os ajustes do próprio Unreal. No Unreal, digite os valores como estão.

Em 58 luzes o arquivo não guarda uma posição própria para a lâmpada, então usamos a do objeto a que ela pertence. Outras 13 luzes avulsas não têm posição nenhuma e ficaram fora da tabela.

## Predefinições

A maioria das luzes só guarda o nome de uma predefinição, como `spLight_OR`, e os valores vêm de três tabelas do jogo (`DT_spLight`, `DT_btmLight`, `DT_tnLight`). As 60 predefinições estão em [`light_presets.csv`](../map/data/light_presets.csv). **Para um mod, é o caminho mais curto: muda-se uma linha e centenas de luzes deveriam acompanhar.** Atenção: o mapa também guarda os valores resultantes em cada luz, e não testamos qual dos dois prevalece no jogo.

O começo do nome diz a cor:

| Nome | Aparência | Temperatura | Cor na tabela |
|---|---|---|---|
| `spLight_OR` | Laranja, o clássico da C1 | 2.800 K (algumas 3.500) | 255, 176, 124 |
| `spLight_OR_wn` | Laranja mais forte, Yokohane | 2.500 K | 255, 168, 89 |
| `spLight_HN`, `spLight_YE` | Amarelo | 3.500 K | 255, 200, 89 |
| `spLight_WH` | Branco | 6.500 K | 255, 255, 255 |
| `spLight_BL` | Branco frio | 7.500 K | 185, 215, 255 |
| `spLight_GR` | Esverdeado, lâmpadas antigas | desligada | 215, 255, 245 |

**Cor ou temperatura, nunca as duas.** Nas predefinições com temperatura, as luzes do mapa têm branco puro como cor, e o tom vem só da temperatura. A cor da tabela só aparece nas luzes sem temperatura, como as esverdeadas.

Força típica: a maioria dos postes de 7.500 a 28.100 cd, com alcance de 9 a 30 m; lâmpadas de túnel de 800 a 1.520 cd, com alcance de 5,5 a 16 m; luzes baixas de 500 a 2.000 cd.

## Que cor em cada estrada

As predefinições de poste mais usadas em cada estrada:

| Estrada | Predefinições |
|---|---|
| C1 | `spLight_OR_s3`, `spLight_OR` (laranja) |
| Yokohane | `spLight_OR_wn`, `spLight_OR_wns` (laranja forte) |
| Wangan | `spLight_HN` (amarelo), `spLight_BL` e `spLight_OR` (muda ao longo do caminho) |
| Rota 9 | `spLight_BL_l2`, `spLight_BL` (branco frio) |
| Rota 11 | `spLight_GR` (esverdeado), `spLight_OR_ls` e `spLight_WH` |

## Luzes especiais

- **Ponte Rainbow** (`BP_lightup_rainbow`): 26 luzes, de (245, 255, 230) a 200.000 cd até (255, 243, 244) a 80.000 cd.
- **Ponte Tsurumi Tsubasa** (`BP_lightup_tsubasa`): 16 luzes, brancas (199, 191, 186) a 500.000 cd e verdes (7, 199, 0) a 700.000 cd.
- **Luzes de preenchimento dos túneis** (`BP_tnLight_J2...`, `_C1...`): até 400.000 cd, com alcance de até 400 m.

## Brilho em volta das lâmpadas

O clarão que se vê em volta da lâmpada não é a luz em si. É uma folha virada para a câmera, nos modelos `SMef_`, com o mestre `Maef_MSprite_TownLight`:

| Material | Cor | Brilho no centro |
|---|---|---|
| `Mief_MSprite_RoadLight_red1` | (1,0; 0,442; 0,286) | 20.000 |
| `Mief_MSprite_RoadLight_red` | (1,0; 0,452; 0,198) | 10.000 |
| `Mief_MSprite_RoadLight_YE` | (1,0; 0,587; 0,0) | 15.000 |
| `Mief_MSprite_RoadLight_white` | (0,417; 0,538; 1,0) | 10.000 |
| `Mief_MSprite_RoadLight_WH` | (0,719; 1,0; 0,846) | 20.000 |
| `Mief_MSprite_RoadLight_green` | (0,5; 1,0; 0,875) | 10.000 |
| `Mief_MSprite_TownLight_blue` | (0,656; 0,663; 1,0) | 20.000 |

`intensity_near` e `intensity_far` definem o brilho de perto e de longe. O `Mief_MSprite_Chika2` pisca uma vez por segundo.

**Se mudar a cor de uma lâmpada, mude também a do clarão**, ou os dois não vão combinar.

## Desempenho

As luzes somem com a distância (`MaxDrawDistance`, com 300 cm de transição). O limite é de 100.000 cm em quase todos os focos e de 30.000 cm em quase todos os retângulos, túneis incluídos. Com milhares de luzes, mantenha esse limite na sua versão.

![Túnel da C1](../map/images/02-c1-orange-tunnel.jpg)

![Ponte Rainbow à noite](../map/images/08-rainbow-bridge-night.jpg)

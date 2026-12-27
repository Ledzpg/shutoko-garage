# Árvores e veículos

![A C1 vista de cima de dia, com árvores](../map/images/10-c1-aerial-day.jpg)

## Plantas 3D

São posicionadas uma a uma em [`placements.csv`](../map/data/placements.csv), com rotação e escala próprias. São 16 modelos de dois pacotes prontos, todos na versão de poucos detalhes (`LP`):

| Pacote | Modelos | Peças | Triângulos, somando os modelos |
|---|---|---|---|
| `VOL9_CoyoteBushes` | 6 arbustos (`SM_Bush_Set_02...`) | 8.678 | 24.456 |
| `VOL3_Oaks` | 10 árvores (`SM_Tree_Set_03...`) | 2.212 | 195.156 |

Os mais usados:

| Modelo | Peças | Escala: menor, típica, maior |
|---|---|---|
| `SM_Bush_Set_02b` | 5.753 | 0,84 / 1,26 / 2,99 |
| `SM_Bush_Set_02c` | 1.927 | 0,79 / 1,31 / 1,75 |
| `SM_Tree_Set_03a` | 1.048 | 0,62 / 1,35 / 2,64 |
| `SM_Bush_Set_02a` | 820 | 0,50 / 0,76 / 3,56 |
| `SM_Tree_Set_03g` | 443 | 0,63 / 1,00 / 1,93 |

As folhas usam `MM_Foliage_Master_01a`, com estas texturas:

| Parâmetro | Final | Conteúdo |
|---|---|---|
| `Albedo` | `_ALB` | Cor, com a forma da folha no alfa. Até 4096 × 4096 |
| `Normal` | `_NRM` | Relevo |
| `RMA` | `_RSA` | Provavelmente aspereza, luz que atravessa a folha e oclusão |
| `Subsurface` | `TX_Fill_01_ALB` | Cor da luz que atravessa a folha |

Nas árvores, a cor é multiplicada por (1,2; 1,061; 0,678), o que deixa as folhas mais amareladas. O material também tem ajustes de vento. Os troncos usam `MM_MasterMaterial_01a`, com uma textura `_RMA` (aspereza, metálico, oclusão).

## Árvores planas: `Masb_ImpTree`

16 materiais, 643 usos. São imagens de árvores em folhas planas, já no lugar dentro dos modelos de cada área, por isso não estão em [`placements.csv`](../map/data/placements.csv). Elas preenchem os parques e a beira da pista. A forma está no alfa. Os modelos terminados em `gr` têm as que ficam junto da pista; *kakiwari* quer dizer cenário pintado.

## Veículos parados

`SM_COM_car_A` (9 peças, escala 0,9) e oito caminhões, `SM_COM_Ytruck_A` a `_H` (34 peças, escala de 1,0 a 1,2). São muito simples, menos de 5.000 triângulos somando os nove, com os detalhes desenhados na textura.

No estacionamento de Daikoku há também 212 peças de carros detalhados: sete carros do próprio jogo, com as rodas em peças separadas. A pintura deles usa os shaders dos carros do jogador. Nossos programas aproveitam só a cor (`BaseColor`), sem brilho nem flocos metálicos, e os vidros saem em cinza.

![Carros parados em Daikoku](../map/images/18-daikoku-cars-day.jpg)

Os carros simples usam `MaPA_car_col`:

| Material | `body_color` | Metálico | Aspereza |
|---|---|---|---|
| `Misr_PA_car_WH` | (1; 1; 1) | 0,85 | 0,5 |
| `Misr_PA_car_BK` | (0,245; 0,245; 0,245) | 0,85 | 0,3 |
| `Misr_PA_car_BL` | (0; 0; 1) | 0,85 | 0,3 |
| `Misr_PA_car_RD` | (1; 0; 0,084) | 0,85 | 1,0 |

A pintura, lida no shader compilado (`Param_light` vale 1 e `Param_shadow` 0 quando o material não diz outra coisa):

```
pintura = (mask.B + Param_shadow) * body_color * (mask.G * Param_light + body_color)
cor = pintura + mask.R * (tex_color - pintura)
```

`mask` é a `Tsr_COM_car_c` e `tex_color` é a `Tsr_COM_car`: onde o vermelho da máscara é 1 (vidros, faróis, placas), a imagem aparece como é.

## Água

O mar e os canais usam `Ma_mirror`, com as ondulações de `Tsr_water_n` e a máscara `Tsr_seaemimask`. É uma superfície plana que reflete a cena. Como não tem textura de cor, sai cinza na extração: use no lugar um material escuro e bem liso.

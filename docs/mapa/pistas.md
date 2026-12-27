# Pistas

![C1 à noite, com faixas e placas iluminadas](../map/images/06-c1-signs-night.jpg)

## O que os nomes dos modelos querem dizer

Os modelos de pista seguem `SMsr_<área>_<número>_<parte>`. A parte, deduzida pelos materiais dentro de cada modelo:

| Parte | Modelos | Conteúdo |
|---|---|---|
| `r` | 570 | A pista em si e a parte de baixo do viaduto |
| `s` | 588 | Acostamentos, meios-fios e chão ao lado da pista |
| `wl`, `wr` | 394, 340 | Muros da esquerda e da direita |
| `wc` | 100 | Divisória central |
| `rj` | 329 | Juntas de dilatação |
| `kb` | 254 | Placas e seus suportes |
| `a` | 245 | Cercas e guarda-corpos |
| `p` | 148 | Pilares |
| `br` | 66 | Pontes e passarelas sobre a pista |
| `gr` | 52 | Plantas |
| `tnl`, `roof` | 30 | Estrutura e teto dos túneis |

## Asfalto

- Quase toda a pista usa um só material, **`Misr_road_01`** (722 usos), do mestre `Masr_MSRoad_Wet`. As variantes `Misr_road_02` a `_04` usam o `Masr_MSRoad`.
- As texturas ficam fixas dentro do mestre, por isso não aparecem em [`materials.csv`](../map/data/materials.csv): `T_Rough_Asphalt_vewncdffw_2K_D` (cor), `_N` (relevo) e `_ORDp` (R é oclusão, G é aspereza), com um mapa de desgaste (`Tsr_road_01_m` ou `Tsr_road_02_m`) e ruído por cima.
- Cor média do asfalto: RGB (79, 77, 74).
- Uma repetição da textura cobre cerca de **6 m** de pista.
- O mapa de desgaste é o parâmetro *Wadachi*, "marca de rodas" em japonês.
- **"Wet" (molhado) é só um nome.** A fórmula não tem água, chuva nem poça. O que o `Masr_MSRoad_Wet` tem a mais que o `Masr_MSRoad` são manchas grandes e suaves, e uma segunda imagem de cor.
- `Misr_road_red_01` é o piso vermelho antiderrapante: o mesmo material mostrando essa segunda imagem, `Tsr_road_red` (`Param_Col` = 1).

### A fórmula do asfalto

`desgaste` é a textura *Wadachi*, e os dois ruídos são lidos pela posição no mundo, não pelo UV:

```
mancha    = saturate(ruídoB(posição / 2 km) * 5 - 2) * (ruídoA(posição / 20 m) - 0.5)
cor       = Albedo * (1 - 0.667 * desgaste.G) + mancha * 0.04
aspereza  = ORDp.G * desgaste.G + mancha.R * 0.04
oclusão   = ORDp.R * desgaste.B
metálico  = 0            specular = 0.5
```

Ou seja, as manchas têm um desenho que se repete a cada 20 m e que aparece e some segundo outro, de 2 km. O `Masr_MSRoad` é igual, sem as manchas. Onde o verde do mapa de desgaste é alto, o asfalto fica mais escuro e áspero; onde é baixo, mais claro e liso.

## Faixas

| Material | Uso |
|---|---|
| `Misr_line` | Faixa branca contínua |
| `Misr_line_br`, `_br_03` | Faixa tracejada |
| `Misr_line_y` | Faixa amarela |

As faixas são tiras de geometria logo acima do asfalto, **não fazem parte da textura da pista**. A textura `Tsr_line_c` tem 1024 × 64, com bordas gastas e a forma no alfa. Cor da tinta: cerca de RGB (196, 197, 197). O `mul_rough` é 0,47, então a tinta brilha mais que o asfalto.

## Letras e setas

São 87 materiais do mestre `MaPA_mj` (*moji* é "letra" em japonês), usados 848 vezes. Cada um é uma textura de 256 × 512, ou parecida, com a forma no alfa. **Sem o recorte, elas aparecem como retângulos pretos.** Os mais usados:

| Material | Significado | Usos |
|---|---|---|
| `Misr_mj_ya_s` | Seta reta | 136 |
| `Misr_mj_ya_bunki` | Seta de bifurcação | 97 |
| `Misr_mj_deguchi` | 出口, saída | 57 |
| `Misr_mj_honsen` | 本線, pista principal | 51 |
| `Misr_mj_gouryuucyuui_...` | 合流注意, atenção à junção | 57 |

Outros trazem destinos: `wangan`, `ginza`, `haneda`, `kuukou` (aeroporto), `yokoyokodouro`.

## Juntas e áreas listradas

`Misr_joint_a` e `Misr_joint_b` são as juntas metálicas entre os trechos do viaduto. `Misr_zeb_b` é a área listrada antes de uma bifurcação; uma repetição cobre cerca de 3,3 m.

## Muros e estruturas

Tamanho de uma repetição da textura nos materiais mais usados:

| Material | Metros | Uso |
|---|---|---|
| `Misr_wal_01` | 3,0 | Muro lateral de concreto |
| `Misr_fence_01` | 2,2 | Barreira de som |
| `Misr_enseki_1` | 2,8 | Meio-fio |
| `Misr_botom_s_01`, `_u_01` | 5,3 e 8,2 | Lateral e parte de baixo do viaduto |
| `Misr_hashira_kon_01` | 5,8 | Pilar de concreto |
| `Misr_jimen_01`, `_03` | 10,0 | Chão |

Palavras japonesas úteis nos nomes: *hashira* pilar, *kon* concreto, *tetsu* ferro, *jimen* chão, *enseki* meio-fio, *kanaami* tela de arame, *hodoukyou* passarela, *saku* grade, *ura* parte de trás.

## Túneis

Paredes e lâmpadas de túnel usam o `Masr_Imptnl`:

| Parâmetro | O que faz |
|---|---|
| `tex_emi` | Onde a superfície brilha |
| `emi_col` | Cor do brilho. `Misr_lamp101` usa (1,0; 0,6; 0,3), laranja |
| `Light_Index` | Qual brilho usar, de uma tabela comum a todos os túneis (`MPC_Masr_Tnl_emi`) |

O brilho final é `tex_emi × emi_col × brilho`:

| `Light_Index` | Brilho | | `Light_Index` | Brilho |
|---|---|---|---|---|
| 0 (padrão) | 1 | | 6 | 40 |
| 1 | 2.000 | | 7 | 80 |
| 2 | 2.500 | | 8 | 30 |
| 3 | 1.000 | | 9 | 150 |
| 4 | 500 | | 10 | 10 |
| 5 | 300 | | | |

Mudar um número dessa tabela muda todos os túneis que o usam.

As lâmpadas mais usadas são `Misr_lamp201` (383) e `Misr_lamp101` (361). A textura que brilha só faz a lâmpada parecer acesa. A luz que cai na pista vem de objetos de luz separados: veja [Iluminação](iluminacao.md).

## Colisão

Os 21 modelos em `Models/Course/Colli` usam `Ma_ColliRoad` e `Ma_ColliWall`. São invisíveis no jogo.

![Wangan de dia, com arbustos na divisória central](../map/images/11-wangan-day.jpg)

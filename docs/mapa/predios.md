# Prédios

![Prédios em volta da C1 à noite](../map/images/01-c1-night-buildings.jpg)

São quatro tipos, do mais detalhado ao mais simples.

## 1. Prédios com salas falsas: `M_NightBuildingA`

463 materiais, 1.461 usos. São os prédios perto da pista. A parede é plana, e o shader desenha salas atrás das janelas, que se deslocam conforme o ponto de vista (*parallax*). Vêm de um pacote pronto, o `Parallax_Night_Building_Material`.

| Parâmetro | O que faz |
|---|---|
| `Building Tex` | Textura da parede. **Alfa 0 é vidro, alfa 255 é parede** |
| `Window Mask`, `Lighting Mask` | Quais janelas ficam acesas, e com que luz |
| `Storey Height` | Altura de um andar em cm, de 165 a 910. As mais comuns são 360, 415 e 350 |
| `Storey Mask Offset`, `Lighting Mask Random Offest` | Variam as janelas acesas de um prédio para outro (o erro de escrita é do jogo) |
| `Glass Color` | Quase sempre (0,112; 0,140; 0,146), um cinza-azulado escuro |
| `Glass Metallic` | 0 ou 0,7 |
| `Light Emissive` | Brilho das salas. 50 ou 30 em três materiais, padrão no resto |
| `Lights Overlay Color` | (0,302; 0,219; 0,074), um amarelo quente |
| `Interior Repeat_U`, `Interior Scale_Z` | Largura e profundidade das salas |
| `Fix UV Index` | Sempre 2 |

O nome do material diz tudo: `Miim_wallw_gray_360A` é parede cinza com andares de 360 cm, variante A. Cores: *siro* branco, *kuro* preto, *aka* vermelho, *ao* azul, *cha* marrom, `gray` cinza, `glass` vidro.

**Jeito simples de imitar:** onde o alfa de `Building Tex` é 0, desenhe vidro escuro. Depois sorteie algumas janelas, andar por andar, e faça-as brilhar em amarelo-claro.

## 2. Janelas na textura: `Masb_ImpWin`

177 materiais, 3.027 usos. A parede vem de `tex_color` e as janelas acesas de `tex_emi`, quase sempre `Tsr_window` ou `Tsr_window2` (1024 × 2048). Elas são quase todas pretas: só algumas janelas estão acesas. Uma repetição cobre cerca de 70 m de parede.

## 3. Paredes simples: `Masb_ImpBase` e `Masb_ImpMask`

134 materiais e 4.410 usos, mais 31 e 850 nas recortadas. Quando há luz, o `mul_emi` também dá o tom, por exemplo (80, 100, 100).

## 4. Horizonte distante: `Masb_zzImpWin` e `Masb_zzImpBase`

Os modelos que começam com `zz_` são o fundo distante. Eles têm iluminação própria: `amb_intensity` 0,1 (luz ambiente fixa) e `vcl_intensity` de 0,1 a 0,5 (provavelmente a força da cor dos vértices). São enormes, então dê à câmera um alcance de visão longo.

## Luzes vermelhas no topo: `Masb_KouRed`

São as luzes de aviso para aeronaves.

| | Vermelha (`Misb_KouRed_0`) | Branca (`Misb_KouWh_0`) |
|---|---|---|
| Usos | 27 | 2 |
| Cor | (1,0; 0,0; 0,083) | (1; 1; 1) |
| Ciclo do pisca | 2 s | 1,5 s |
| Brilho de perto e de longe | 20 e 0,5 | 20 e 0,5 |
| Chega ao valor "de longe" em | 20.000 cm | 20.000 cm |

![A C1 vista de cima à noite, entre os prédios](../map/images/09-c1-aerial-night.jpg)

# Prédios

![Prédios em volta da C1 à noite](../map/images/01-c1-night-buildings.jpg)

São quatro tipos, do mais detalhado ao mais simples.

## 1. Prédios com salas falsas: `M_NightBuildingA`

470 materiais, 1.473 usos. São os prédios perto da pista. A parede é plana, e o shader desenha salas atrás das janelas, que se deslocam conforme o ponto de vista (*parallax*). Vêm de um pacote pronto, o `Parallax_Night_Building_Material`.

| Parâmetro | O que faz |
|---|---|
| `Building Tex` | Textura da parede. **Alfa 0 é vidro, alfa 255 é parede** |
| `Window Mask`, `Lighting Mask` | Quais janelas ficam acesas, e com que luz |
| `Storey Height` | Altura de um andar em cm, de 165 a 910. As mais comuns são 360, 415 e 350 |
| `Storey Mask Offset`, `Lighting Mask Random Offest` | Variam as janelas acesas de um prédio para outro (o erro de escrita é do jogo) |
| `Glass Color` | Quase sempre (0,112; 0,140; 0,146), um cinza-azulado escuro |
| `Glass Metallic` | 0 ou 0,7 |
| `Light Emissive` | Brilho das salas. 50 ou 30 em três materiais, 1 no resto |
| `Lights Overlay Color` | (0,302; 0,219; 0,074), um amarelo quente |
| `Interior Repeat_U`, `Interior Scale_Z` | Largura e profundidade das salas |
| `Fix UV Index` | Sempre 2 |

O nome do material diz tudo: `Miim_wallw_gray_360A` é parede cinza com andares de 360 cm, variante A. Cores: *siro* branco, *kuro* preto, *aka* vermelho, *ao* azul, *cha* marrom, `gray` cinza, `glass` vidro.

**Como o shader faz**, para cada ponto da parede:

1. `parede` vem de `Window Mask`: 1 é parede, 0 é vidro. Tudo o que vem a seguir só acontece no vidro.
2. O andar é contado pela **altura no mundo**, dividida por `Storey Height`, e não pelo UV. A posição do prédio sorteia uma linha da máscara de luz, então prédios iguais não acendem as mesmas janelas.
3. `Lighting Mask` (`T_LightingMask_08` ou `_09`) diz se aquela janela está acesa e com que cor.
4. A sala é uma caixa: a linha de visão é seguida até o fundo, que mostra uma das 16 salas de `T_Offices_01a` (4 × 4), sorteada. As cortinas vêm de outra imagem 4 × 4 e são quase transparentes (`Curtain Opacity` 0,03).
5. `sala = (imagem × 3)^1,5`, no máximo 1, mais `alfa da imagem × 40`: o alfa marca as lâmpadas fluorescentes do teto (*keikoutou*).
6. `emissão = sala × máscara de luz × (1 − parede) × Light Emissive`.

O vidro em si é bem liso (aspereza 0, metálico 0,7).

**Jeito simples de imitar:** onde o alfa de `Building Tex` é 0, desenhe vidro escuro. Depois sorteie algumas janelas, andar por andar, e faça-as brilhar em amarelo-claro.

## 2. Janelas na textura: `Masb_ImpWin`

177 materiais, 3.028 usos. A parede vem de `tex_color` e as janelas acesas de `tex_emi`, quase sempre `Tsr_window` ou `Tsr_window2` (1024 × 2048). Elas são quase todas pretas: só algumas janelas estão acesas. Uma repetição cobre cerca de 70 m de parede.

**As duas imagens usam canais de UV diferentes:** `tex_color` e o relevo da parede usam o segundo, e `tex_emi` usa o primeiro. Com um canal só, as paredes saem esticadas ou com as janelas no lugar errado. Os modelos do [`extract_models.py`](../map/scripts/extract_models.py) já indicam o canal certo.

```
parede    = alfa de tex_color                                1 é parede, 0 é vidro
cor       = tex_color * mul_color * parede
emissão   = tex_emi * mul_emi * 0.5 * (1 - parede)^2         mul_emi é 300 por padrão
aspereza  = 0.05 no vidro, 1 na parede
```

O vidro também tem um reflexo fraco de uma imagem fixa do entorno (`env_intensity`, 0,004).

## 3. Paredes simples: `Masb_ImpBase` e `Masb_ImpMask`

134 materiais e 4.421 usos, mais 32 e 853 nas recortadas. Quando há luz, o `mul_emi` também dá o tom, por exemplo (80, 100, 100).

## 4. Horizonte distante: `Masb_zzImpWin` e `Masb_zzImpBase`

Os modelos que começam com `zz_` são o fundo distante. O `Masb_zzImpBase` tem uma luz fixa própria, feita de `amb_intensity` e da cor dos vértices vezes `vcl_intensity`: veja [Texturas e materiais](texturas-e-materiais.md#cores-nos-vértices). O `Masb_zzImpWin` funciona como o `Masb_ImpWin`, inclusive nos dois canais de UV: `emissão = tex_emi × mul_emi × (1 − parede)`. São enormes, então dê à câmera um alcance de visão longo.

## Luzes vermelhas no topo: `Masb_KouRed`

São as luzes de aviso para aeronaves.

| | Vermelha (`Misb_KouRed_0`) | Branca (`Misb_KouWh_0`) |
|---|---|---|
| Usos | 27 | 2 |
| Cor | (1,0; 0,0; 0,083) | (1; 1; 1) |
| Ciclo do pisca | 2 s | 1,5 s |
| Brilho de perto e de longe | 20 e 0,5 | 20 e 0,5 |
| Distância em que chega ao valor "de longe" (`folloff_far`) | 20.000 m | 20.000 m |
| `constant`, `hight` | 3 e −0,2 | 3 e −0,2 |

A luz não liga e desliga: ela cresce e some aos poucos. `f` é a posição no ciclo, de 0 a 1, e o U do modelo a desloca, então as lâmpadas não piscam todas juntas:

```
pulso  = saturate((2 * min(f, 1 - f) - 0.5) * constant + 0.5 + hight)
brilho = max(perto * (1 - saturate((distância - início) / (fim - início)))^4, longe)
```

![A C1 vista de cima à noite, entre os prédios](../map/images/09-c1-aerial-night.jpg)

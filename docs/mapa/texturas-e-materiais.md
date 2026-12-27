# Texturas e materiais

## Visão geral

| Item | Quantidade |
|---|---|
| Modelos | 4.667 (9,1 milhões de triângulos, 12,7 milhões de vértices) |
| Materiais | 2.326, feitos sobre 63 materiais mestres (cerca de 20 deles só nos estacionamentos, quase todos dos carros parados em Daikoku) |
| Texturas | 2.425 |

O **material mestre** contém o shader. Cada material (instância) só preenche os valores: quais texturas, quais cores, quais números. Para refazer o visual, crie um shader por mestre e alimente com [`materials.csv`](../map/data/materials.csv).

## Começo dos nomes

| Começo | Significado |
|---|---|
| `Ma...` | Material mestre |
| `Mi...` | Instância de material |
| `T...` | Textura |
| `...sr_` | Pista e beira da pista |
| `...sb_`, `...3b_` | Prédios e arredores |
| `...PA_` | Também usado nos estacionamentos (PA) |
| `...ef_` | Efeitos de luz |

## Nomes das texturas

| Final | Uso | Formato comum |
|---|---|---|
| `_c` ou nada | Cor (`tex_color`) | DXT1 (BC1), DXT5 (BC3) ou BC7 com transparência |
| `_n`, `_nml`, `_N` | Relevo (`tex_normal`) | BC5 |
| `_m` | Propriedades da superfície (`tex_other`) | DXT1 |
| `_e` | Luz que a superfície emite (`tex_emi`) | DXT1 ou BC7 |

Formatos: 1.495 DXT1, 482 BC7, 144 BC5, 69 DXT5 e 235 em outros formatos. A maioria tem 128, 256, 512 ou 1024 pixels. As árvores chegam a 4096.

Os mapas de relevo estão no estilo DirectX (o do Unreal): só vermelho e verde são gravados, e o azul é calculado. Os `.png` do [`extract_models.py`](../map/scripts/extract_models.py) já saem convertidos para o estilo OpenGL.

## A textura `_m`

Médias por canal, de 0 a 255:

| Textura | R | G | B |
|---|---|---|---|
| `Tsr_com_concB_m` (concreto) | 0 | 232 | 233 |
| `Tsr_com_metalA_m` (metal) | 255 | 120 | 233 |
| `Tsr_com_metalB_m` (metal) | 255 | 92 | 233 |
| `Tsr_com_pole_m` (poste) | 246 | 52 | 255 |
| `Tsr_com_aspA_m` (asfalto) | 0 | 224 | 202 |
| `Tsr_wal_tnl_01_m` (parede de túnel) | 0 | 75 | 211 |

**R = metálico, G = aspereza, B = oclusão de ambiente.** Os shaders compilados confirmam. O R só vale quando `mul_metal` é maior que 0, e o padrão é 0. Por isso a `Tsr_wal_08_m`, um muro de concreto com R em 255, não fica com cara de metal. O asfalto usa as texturas `_m` dele de outro jeito: veja [Pistas](pistas.md).

## A fórmula comum

A maioria dos mestres (`Masr_ImpBase`, `MaPA_ImpBase`, `MaPA_joint`, `Masr_Imptnl` e suas variantes) faz isto:

```
uv        = uv * (Uscale, Vscale) + (Ushift, Vshift)
cor       = min(tex_color * mul_color, 1)
metálico  = tex_other.R * mul_metal
aspereza  = tex_other.G * mul_rough                            se mul_rough for menor que 1
            G + (mul_rough - 1) * (1 - G)                      se for 1 ou mais
oclusão   = tex_other.B
emissão   = tex_emi * mul_emi
specular  = 0.5
```

Ou seja, um `mul_rough` acima de 1 leva a superfície em direção ao totalmente áspero, sem passar do limite. No `Masr_ImpMask` a aspereza é sempre a multiplicação simples, e `spe` é o specular.

## Parâmetros comuns

| Parâmetro | O que faz |
|---|---|
| `tex_color`, `tex_normal`, `tex_other`, `tex_emi` | As quatro texturas |
| `mul_rough` | Altera a aspereza (0,15 a 1,32), conforme a fórmula acima |
| `mul_metal` | Multiplica o metálico (0 a 1,5) |
| `normal_intensity` | Força do relevo (0,05 a 10) |
| `mul_color` | Multiplica a cor |
| `mul_emi` | Multiplica a luz emitida (0,04 em placas fracas, até 500 em painéis) |
| `RefractionDepthBias` | Ajuste do próprio Unreal, sem uso visível aqui. Ficou fora da tabela |

## Valores padrão

Um material só guarda o que é diferente do mestre. O [`masters.csv`](../map/data/masters.csv) tem o que vale para o resto: 571 valores iniciais de 42 mestres (os dos carros não entram). Os mais comuns são `mul_rough` 0,7, `mul_metal` 0, `normal_intensity` 1, `mul_color` branco e `mul_emi` 1. Quando falta a `tex_other`, o mestre usa branco liso. Os dois mestres de colisão e o do espelho não têm parâmetros.

## Materiais trocados em peças específicas

Uma peça do mapa pode usar materiais diferentes dos do modelo dela. A coluna `materials` de [`placements.csv`](../map/data/placements.csv), [`object_pieces.csv`](../map/data/object_pieces.csv) e [`parking_pieces.csv`](../map/data/parking_pieces.csv) lista essas trocas como `posição=material`, contando os materiais do modelo a partir de 0. Vazia quer dizer que nada muda.

É raro. Na via expressa:

| Peça | Quantidade | O que muda |
|---|---|---|
| `SM_COM_car_A` (carros parados) | 7 | Pintura: 5 brancos, 2 pretos |
| `SM_stop_fL_10_`, `SM_stop_fR_10_` (bloqueios) | 5 | Seta 10 vezes mais fraca, para túneis |
| `SM_PAdaikoku_tower` | 1 | A versão iluminada da torre |
| `SMef_k2_009_lamps` | 1 | Cor do clarão em volta das lâmpadas |
| `SMsb_ps3_C1_BUIL_aka_001A_Rtcube` | 1 | Outro desenho de janelas |

Nos estacionamentos são 171: 140 rodas, 25 carros e a torre em Daikoku, duas janelas em Hakozaki, duas peças em Shibaura e uma em Heiwa. Outras 15 peças da via expressa gravam uma "troca" pelo material que já tinham, então ficaram de fora.

O [`extract_models.py`](../map/scripts/extract_models.py) salva mais um `.glb` para cada combinação, com `@` e um código no fim do nome, e os outros programas escolhem o certo.

## Principais materiais mestres

"Usos" conta quantas partes de modelos usam o mestre.

| Mestre | Materiais | Usos | Para quê |
|---|---|---|---|
| `Masr_ImpBase` | 328 | 8.284 | Estruturas da pista: muros, pilares, parte de baixo |
| `Masb_ImpBase` | 134 | 4.421 | Paredes simples de prédios |
| `Masb_ImpWin` | 177 | 3.028 | Prédios com janelas desenhadas na textura |
| `Masr_ImpMask` | 125 | 1.926 | Cercas e outras partes recortadas |
| `MaPA_ImpBase` | 26 | 1.776 | Acostamentos, meios-fios, chão dos estacionamentos |
| `M_NightBuildingA` | 470 | 1.473 | Prédios com salas falsas |
| `Masr_Imptnl` | 61 | 1.093 | Paredes e lâmpadas de túnel |
| `MaPA_line` | 5 | 1.072 | Faixas da pista |
| `Masr_ImpKanban` | 392 | 868 | Placas |
| `Masb_ImpMask` | 32 | 853 | Partes recortadas de prédios |
| `MaPA_mj` | 87 | 848 | Letras e setas no chão |
| `Masr_MSRoad_Wet` | 2 | 734 | Asfalto principal |
| `Masb_ImpTree` | 16 | 643 | Árvores planas |
| `MaPA_joint` | 3 | 610 | Juntas de dilatação e áreas listradas |

## Transparência

Estes mestres usam o alfa da textura de cor como recorte (aparece ou não, sem meio-termo): todos com `Mask`, `Tree` ou `Foliage` no nome, `MaPA_line` e `MaPA_mj`. Os que têm `MSprite` ou `_add` somam luz por cima da imagem, e os de vidro são translúcidos.

No `M_NightBuildingA` o alfa não é transparência: veja [Prédios](predios.md).

## Cores nos vértices

**O jogo ignora a cor dos vértices nas pistas e nos prédios comuns.** Dos 4.530 modelos da via expressa que conferimos, 4.338 têm essa cor: em 3.516 ela é preto puro e em 822 tem outros valores. Mas os shaders compilados de 38 dos 42 mestres usados na via expressa, incluindo os de pista, muro, túnel, placa e janela, não a usam para desenhar a superfície. Conferimos todos os pixel shaders deles, nas versões DirectX 11 (SM5) e DirectX 12 (SM6). Essas cores provavelmente sobraram de uma versão antiga do material. **Ao refazer o mapa, ignore-as também:** se multiplicar a textura por elas, tudo fica preto.

Quatro mestres usam a cor:

| Mestre | Onde | O que faz com a cor |
|---|---|---|
| `Masb_zzImpBase` | Horizonte distante (`zz_...`) | Luz pré-calculada: `cor da superfície × (cor do vértice² × vcl_intensity + ambiente)`, somada como luz emitida. `vcl_intensity` é 0,1 |
| `MaPA_car_col` | Veículos parados | A mesma ideia, `cor do vértice² + (0,04; 0,053; 0,08)`. Nesses modelos a cor é preta, então só sobra a luz azulada fixa |
| `M_Glass_CleanMaster` | Três prédios | O vermelho altera o vidro por `1 + (vermelho − 1) × 0,5` (`VertexPaint_Influence`) |
| `MM_Foliage_Master_01a` | Arbustos 3D | O vermelho é a oclusão de ambiente: escurece o interior da planta |

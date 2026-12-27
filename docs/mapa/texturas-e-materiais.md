# Texturas e materiais

## Visão geral

| Item | Quantidade |
|---|---|
| Modelos | 4.530 (8,5 milhões de triângulos, 12,1 milhões de vértices) |
| Materiais | 2.050, feitos sobre 40 materiais mestres |
| Texturas | 2.160 |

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

Formatos: 1.462 DXT1, 480 BC7, 130 BC5, 46 DXT5 e 42 em outros formatos. A maioria tem 128, 256, 512 ou 1024 pixels. As árvores chegam a 4096.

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

**Provável: R = metálico, G = aspereza, B = oclusão de ambiente.** Metais têm R perto de 255, concreto e asfalto têm 0, e o que brilha tem G baixo. Há exceções, como `Tsr_wal_08_m`, um muro com R em 255, e as texturas `_m` dos mestres de asfalto, em que o R é sempre 255 e pode ter outro significado.

## Parâmetros comuns

| Parâmetro | O que faz |
|---|---|
| `tex_color`, `tex_normal`, `tex_other`, `tex_emi` | As quatro texturas |
| `mul_rough` | Multiplica a aspereza (0,15 a 1,32) |
| `mul_metal` | Multiplica o metálico (0 a 1,5) |
| `normal_intensity` | Força do relevo (0,05 a 10) |
| `mul_color` | Multiplica a cor |
| `mul_emi` | Multiplica a luz emitida (0,04 em placas fracas, até 500 em painéis) |
| `RefractionDepthBias` | Ajuste do próprio Unreal, sem uso visível aqui. Ficou fora da tabela |

## Principais materiais mestres

"Usos" conta quantas partes de modelos usam o mestre.

| Mestre | Materiais | Usos | Para quê |
|---|---|---|---|
| `Masr_ImpBase` | 311 | 8.143 | Estruturas da pista: muros, pilares, parte de baixo |
| `Masb_ImpBase` | 134 | 4.410 | Paredes simples de prédios |
| `Masb_ImpWin` | 177 | 3.027 | Prédios com janelas desenhadas na textura |
| `Masr_ImpMask` | 124 | 1.901 | Cercas e outras partes recortadas |
| `MaPA_ImpBase` | 23 | 1.745 | Acostamentos, meios-fios, chão dos estacionamentos |
| `M_NightBuildingA` | 463 | 1.461 | Prédios com salas falsas |
| `Masr_Imptnl` | 59 | 1.082 | Paredes e lâmpadas de túnel |
| `MaPA_line` | 4 | 1.066 | Faixas da pista |
| `Masr_ImpKanban` | 392 | 868 | Placas |
| `Masb_ImpMask` | 31 | 850 | Partes recortadas de prédios |
| `MaPA_mj` | 81 | 828 | Letras e setas no chão |
| `Masr_MSRoad_Wet` | 2 | 724 | Asfalto principal |
| `Masb_ImpTree` | 16 | 640 | Árvores planas |
| `MaPA_joint` | 3 | 598 | Juntas de dilatação e áreas listradas |

## Transparência

Estes mestres usam o alfa da textura de cor como recorte (aparece ou não, sem meio-termo): todos com `Mask`, `Tree` ou `Foliage` no nome, `MaPA_line` e `MaPA_mj`. Os que têm `MSprite` ou `_add` somam luz por cima da imagem, e os de vidro são translúcidos.

No `M_NightBuildingA` o alfa não é transparência: veja [Prédios](predios.md).

## Cores nos vértices

Quase todos os modelos de pista e de prédio têm cor nos vértices, mas na maioria é preto puro (0, 0, 0). Não sabemos o que o shader faz com ela. Não multiplique a textura por essa cor, ou tudo fica preto.

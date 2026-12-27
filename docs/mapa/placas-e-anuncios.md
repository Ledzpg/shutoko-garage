# Placas e anúncios

![C1 de dia, com placas de trânsito e anúncios nos prédios](../map/images/07-c1-signs-day.jpg)

*Kanban* é "placa" em japonês, e é a palavra usada nos arquivos.

## Placas de trânsito

| Mestre | Materiais | Usos | Para quê |
|---|---|---|---|
| `Masr_ImpKanban` | 392 | 868 | Placas retangulares |
| `Masr_ImpKanbanMask` | 67 | 319 | Placas recortadas: redondas, escudos, setas de curva |

| Parâmetro | O que faz |
|---|---|
| `tex_color` | O desenho da placa |
| `tex_Signref` | Quanto reflete: `Tdf_sRGB_50` é cinza médio liso (57 materiais), `Tdf_sRGB_100` é branco (32) |
| `tex_emi`, `mul_emi` | Placas que brilham. Em geral (0,3; 0,3; 0,3), de 0,04 a 0,5 |
| `tex_normal` | Relevo |

É provável que o `tex_Signref` imite a película refletiva, que devolve a luz dos faróis. Não lemos a fórmula.

Os materiais com `..._ura` são o verso da placa. As faces têm um lado só: **se você desenhar os dois lados, verá a escrita espelhada por trás.**

Placas mais usadas:

| Material | Significado | Usos |
|---|---|---|
| `Misr_kbs_cr_oogata1` | Veículos grandes | 108 |
| `Misr_kbs_dia_gouryu` | Losango, junção | 74 |
| `Misr_kbs_dia_curve_r` | Losango, curva à direita | 45 |
| `Misr_kbs_lname_haneda`, `_kan`, `_yokohane` | Nomes das rotas | 74 |
| `Misr_kbs_hijo_kaidan` | Escada de emergência | 24 |
| `Misr_kbs_cr_40`, `_50`, `_60` | Limites de velocidade | 33 |

Para trocar uma placa pela sua, substitua a textura em `tex_color` e mantenha a mesma proporção.

## Anúncios de patrocinadores

São 54 materiais do mestre `Ma_MK_`, um por marca, como `Mi_MK_ENKEI` e `Mi_MK_WORK`. Cada um tem um só parâmetro, `tex`, com a imagem. Por isso são os anúncios mais simples de trocar. As marcas pertencem aos seus donos.

## Painéis animados

`Masr_ImpAnim` (21 materiais, 265 usos) e `Masr_ImpAnim_add` (4, 115 usos) mostram vários quadros guardados em uma só textura, como uma tira de filme.

| Parâmetro | O que faz |
|---|---|
| `koma_tate` | Quantidade de quadros de cima para baixo |
| `koma_yoko` | Quantidade de quadros da esquerda para a direita |
| `Anim_speed` | Velocidade. Número negativo anda para trás |
| `mul_emi` | Brilho, de 20 a 500 |

Exemplos:

| Material | Quadros (altura × largura) | Velocidade | Brilho | Usos |
|---|---|---|---|---|
| `Misr_chika2_01_00` | 2 × padrão | 1 | 500 | 117 |
| `Misr_denko_r_00` | padrão | 1 | 100 | 107 |
| `Misr_shock_shingou_00` | 1 × 4 | 1 | 500 | 92 |
| `Misr_shingou_light_00` | 2 × 1 | 1 | 100 | 17 |
| `Mi3b_syowa_00_sh` | 8 × 4 | 0,2 | padrão | 1 |
| `Misb_kan_p1_00_sh` | 16 × 4 | 0,05 | padrão | 1 |

"Padrão" quer dizer que o valor vem do mestre e não foi lido. A unidade de `Anim_speed` também não foi confirmada.

*Chika* quer dizer piscar, *denko* é painel eletrônico e *shingou* é semáforo.

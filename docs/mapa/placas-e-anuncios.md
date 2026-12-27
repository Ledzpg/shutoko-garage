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
| `tex_emi` | Placas que brilham. A força é fixa, 55 |
| `mul_emi` | Está guardado em muitas placas, mas o shader não usa |
| `tex_normal` | Relevo |

**As placas imitam película refletiva: acendem quando seus faróis apontam para elas.** O jogo informa ao shader onde está o carro do jogador e para onde ele aponta (`MPC_SignRetroreflection`), e a fórmula é:

```
força     = saturate(dot(normal da placa, direção até o carro)) ^ 4    a placa está virada para o carro
          * saturate(dot(direção do carro, direção até a placa)) ^ 100 o carro aponta para a placa
          * (1 - distância / 150 m)                                    mais perto, mais forte
          * 100
refletido = tex_Signref * média(tex_color, tex_color^2) * força
emissão   = refletido + tex_emi * 55
aspereza  = 0.15
```

A potência 100 deixa o facho estreito: a 7° do centro, sobra cerca de metade. A normal da placa é antes inclinada uns 5° para baixo, na direção da pista. Os 459 materiais de placa usam estes mesmos números (`FacingSharpness`, `ConeSharpness`, `Range`, `Gain`). Para refazer o mapa sem carro, use a câmera no lugar dele.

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

São 54 materiais do mestre `Ma_MK_`, um por marca, como `Mi_MK_ENKEI` e `Mi_MK_WORK`. Cada um tem um só parâmetro, `tex`, com a imagem, que também brilha (`emi`, 10 vezes por padrão). Por isso são os anúncios mais simples de trocar. As marcas pertencem aos seus donos.

## Painéis animados

`Masr_ImpAnim` (21 materiais, 265 usos) e `Masr_ImpAnim_add` (4, 116 usos) mostram vários quadros guardados em uma só textura, como uma tira de filme.

| Parâmetro | O que faz |
|---|---|
| `koma_tate` | Quantidade de quadros de cima para baixo |
| `koma_yoko` | Quantidade de quadros da esquerda para a direita |
| `Anim_speed` | Voltas completas por segundo: 0,2 leva 5 segundos para mostrar todos os quadros. Número negativo anda para trás |
| `mul_emi` | Brilho, de 20 a 500 |

```
fase = frac(tempo * Anim_speed)
uv   = (uv + (floor(fase * koma_yoko * koma_tate), floor(fase * koma_tate))) / (koma_yoko, koma_tate)
```

Ou seja, os quadros vão da esquerda para a direita e depois descem uma linha. O `Masr_ImpAnim_sc` não tem quadros: a imagem desliza conforme `tempo × Anim_speed`.

Exemplos:

| Material | Quadros (altura × largura) | Velocidade | Brilho | Usos |
|---|---|---|---|---|
| `Misr_chika2_01_00` | 2 × 1 | 1 | 500 | 117 |
| `Misr_denko_r_00` | 4 × 1 | 1 | 100 | 107 |
| `Misr_shock_shingou_00` | 1 × 4 | 1 | 500 | 92 |
| `Misr_shingou_light_00` | 2 × 1 | 1 | 100 | 17 |
| `Mi3b_syowa_00_sh` | 8 × 4 | 0,2 | 50 | 1 |
| `Misb_kan_p1_00_sh` | 16 × 4 | 0,05 | 50 | 1 |

Quando o material não define um valor, o mestre usa 4 × 1 quadros, velocidade 0,5 e brilho 50 (1 no `Masr_ImpAnim_add`).

*Chika* quer dizer piscar, *denko* é painel eletrônico e *shingou* é semáforo.

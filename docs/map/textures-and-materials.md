# Textures and materials

## Overview

| Item | Amount |
|---|---|
| Models | 4,667 (9.1 million triangles, 12.7 million vertices) |
| Materials | 2,326, built on 63 master materials (about 20 of them only in the parking areas, nearly all for the cars parked at Daikoku) |
| Textures | 2,425 |

A **master material** holds the shader. Each material (material instance) only fills in its values: which textures, which colors, which numbers. To rebuild the look, make one shader per master and feed it from [`materials.csv`](data/materials.csv).

## Name prefixes

| Prefix | Meaning |
|---|---|
| `Ma...` | Master material |
| `Mi...` | Material instance |
| `T...` | Texture |
| `...sr_` | Road and roadside |
| `...sb_`, `...3b_` | Buildings and surroundings |
| `...PA_` | Shared with the parking areas |
| `...ef_` | Light effects |

## Texture names

| Ending | Use | Usual format |
|---|---|---|
| `_c` or none | Color (`tex_color`) | DXT1 (BC1), DXT5 (BC3) or BC7 with transparency |
| `_n`, `_nml`, `_N` | Normal map (`tex_normal`) | BC5 |
| `_m` | Surface properties (`tex_other`) | DXT1 |
| `_e` | Light the surface gives off (`tex_emi`) | DXT1 or BC7 |

Formats: 1,495 DXT1, 482 BC7, 144 BC5, 69 DXT5 and 235 in other formats. Most sizes are 128, 256, 512 and 1024 pixels. The trees go up to 4096.

Normal maps are in the DirectX style (Unreal's): only red and green are stored, and blue is calculated. The `.png` files from [`extract_models.py`](scripts/extract_models.py) are already converted to the OpenGL style.

## The `_m` texture

Averages per channel, from 0 to 255:

| Texture | R | G | B |
|---|---|---|---|
| `Tsr_com_concB_m` (concrete) | 0 | 232 | 233 |
| `Tsr_com_metalA_m` (metal) | 255 | 120 | 233 |
| `Tsr_com_metalB_m` (metal) | 255 | 92 | 233 |
| `Tsr_com_pole_m` (pole) | 246 | 52 | 255 |
| `Tsr_com_aspA_m` (asphalt) | 0 | 224 | 202 |
| `Tsr_wal_tnl_01_m` (tunnel wall) | 0 | 75 | 211 |

**R = metallic, G = roughness, B = ambient occlusion.** The compiled shaders confirm it. R only counts when `mul_metal` is above 0, and the default is 0. That is why `Tsr_wal_08_m`, a concrete wall with R at 255, does not look like metal. The asphalt uses its `_m` textures in another way: see [Roads](roads.md).

## The common formula

Most masters (`Masr_ImpBase`, `MaPA_ImpBase`, `MaPA_joint`, `Masr_Imptnl` and their variants) do this:

```
uv        = uv * (Uscale, Vscale) + (Ushift, Vshift)
color     = min(tex_color * mul_color, 1)
metallic  = tex_other.R * mul_metal
roughness = tex_other.G * mul_rough                            when mul_rough is below 1
            G + (mul_rough - 1) * (1 - G)                      when it is 1 or more
occlusion = tex_other.B
emission  = tex_emi * mul_emi
specular  = 0.5
```

So a `mul_rough` above 1 pushes the surface towards fully rough instead of passing the limit. In `Masr_ImpMask` the roughness is always the simple product, and `spe` is the specular.

## Common parameters

| Parameter | What it does |
|---|---|
| `tex_color`, `tex_normal`, `tex_other`, `tex_emi` | The four textures |
| `mul_rough` | Changes roughness (0.15 to 1.32), as in the formula above |
| `mul_metal` | Multiplies metallic (0 to 1.5) |
| `normal_intensity` | Normal map strength (0.05 to 10) |
| `mul_color` | Multiplies the color |
| `mul_emi` | Multiplies the emitted light (0.04 on dim signs, up to 500 on panels) |
| `RefractionDepthBias` | Unreal's own setting, no visible use here. Left out of the table |

## Default values

A material only stores what is different from its master. [`masters.csv`](data/masters.csv) has what applies to the rest: 571 starting values of 42 masters (the car ones are not in it). The most common ones are `mul_rough` 0.7, `mul_metal` 0, `normal_intensity` 1, `mul_color` white and `mul_emi` 1. When `tex_other` is missing, the master uses plain white. The two collision masters and the mirror have no parameters.

## Materials changed on single pieces

A piece on the map can use other materials than the ones of its model. The `materials` column of [`placements.csv`](data/placements.csv), [`object_pieces.csv`](data/object_pieces.csv) and [`parking_pieces.csv`](data/parking_pieces.csv) lists them as `slot=material`, counting the slots of the model from 0. Empty means nothing changes.

It is rare. On the expressway:

| Piece | Amount | What changes |
|---|---|---|
| `SM_COM_car_A` (parked cars) | 7 | Paint: 5 white, 2 black |
| `SM_stop_fL_10_`, `SM_stop_fR_10_` (barriers) | 5 | Arrow 10 times dimmer, for tunnels |
| `SM_PAdaikoku_tower` | 1 | The version of the tower that is lit up |
| `SMef_k2_009_lamps` | 1 | Color of the glow around the lamps |
| `SMsb_ps3_C1_BUIL_aka_001A_Rtcube` | 1 | Another pattern of windows |

In the parking areas there are 171: 140 wheels, 25 cars and the tower at Daikoku, two windows at Hakozaki, two pieces at Shibaura and one at Heiwa. Another 15 pieces of the expressway store a "change" to the material they already had, so we left them out.

[`extract_models.py`](scripts/extract_models.py) saves one more `.glb` for each combination, with `@` and a code at the end of the name, and the other programs pick the right one.

## Main master materials

"Uses" counts how many model parts use it.

| Master | Materials | Uses | For |
|---|---|---|---|
| `Masr_ImpBase` | 328 | 8,284 | Road structures: walls, pillars, undersides |
| `Masb_ImpBase` | 134 | 4,421 | Plain building walls |
| `Masb_ImpWin` | 177 | 3,028 | Buildings with windows drawn on the texture |
| `Masr_ImpMask` | 125 | 1,926 | Fences and other cut-out parts |
| `MaPA_ImpBase` | 26 | 1,776 | Shoulders, curbs, parking area ground |
| `M_NightBuildingA` | 470 | 1,473 | Buildings with fake rooms |
| `Masr_Imptnl` | 61 | 1,093 | Tunnel walls and lamps |
| `MaPA_line` | 5 | 1,072 | Lane lines |
| `Masr_ImpKanban` | 392 | 868 | Signs |
| `Masb_ImpMask` | 32 | 853 | Cut-out parts of buildings |
| `MaPA_mj` | 87 | 848 | Letters and arrows on the road |
| `Masr_MSRoad_Wet` | 2 | 734 | Main asphalt |
| `Masb_ImpTree` | 16 | 643 | Flat trees |
| `MaPA_joint` | 3 | 610 | Expansion joints and hatched areas |

## Transparency

These masters use the alpha of the color texture as a cut-out (visible or not, no half-tones): everything with `Mask`, `Tree` or `Foliage` in the name, `MaPA_line` and `MaPA_mj`. Masters with `MSprite` or `_add` add light over the picture, and the glass ones are translucent.

In `M_NightBuildingA` the alpha is not transparency: see [Buildings](buildings.md).

## Vertex colors

**The game ignores the vertex colors on roads and ordinary buildings.** Of the 4,530 expressway models we checked, 4,338 have them: 3,516 are plain black and 822 have other values. But the compiled shaders of 38 of the 42 masters used on the expressway, including the road, wall, tunnel, sign and window ones, do not use them to draw the surface. We checked all their pixel shaders, in the DirectX 11 (SM5) and DirectX 12 (SM6) versions. The colors are probably left over from an earlier version of the material. **In a rebuild, ignore them too:** if you multiply the texture by them, everything turns black.

Four masters do use them:

| Master | Where | What it does with the color |
|---|---|---|
| `Masb_zzImpBase` | Distant skyline (`zz_...`) | Baked light: `surface color × (vertex color² × vcl_intensity + ambient)`, added as emitted light. `vcl_intensity` is 0.1 |
| `MaPA_car_col` | Parked vehicles | The same idea, `vertex color² + (0.04, 0.053, 0.08)`. The colors are black on these models, so only the fixed bluish light is left |
| `M_Glass_CleanMaster` | Three buildings | Red changes the glass by `1 + (red − 1) × 0.5` (`VertexPaint_Influence`) |
| `MM_Foliage_Master_01a` | 3D bushes | Red is the ambient occlusion: it darkens the inside of the plant |

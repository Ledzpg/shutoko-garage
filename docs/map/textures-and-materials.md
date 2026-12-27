# Textures and materials

## Overview

| Item | Amount |
|---|---|
| Models | 4,530 (8.5 million triangles, 12.1 million vertices) |
| Materials | 2,050, built on 40 master materials |
| Textures | 2,160 |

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

Formats: 1,462 DXT1, 480 BC7, 130 BC5, 46 DXT5 and 42 in other formats. Most sizes are 128, 256, 512 and 1024 pixels. The trees go up to 4096.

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

**Likely: R = metallic, G = roughness, B = ambient occlusion.** Metals have R close to 255, concrete and asphalt have 0, and shiny things have a low G. There are exceptions, such as `Tsr_wal_08_m`, a wall with R at 255, and the `_m` textures of the asphalt masters, where R is always 255 and may mean something else.

## Common parameters

| Parameter | What it does |
|---|---|
| `tex_color`, `tex_normal`, `tex_other`, `tex_emi` | The four textures |
| `mul_rough` | Multiplies roughness (0.15 to 1.32) |
| `mul_metal` | Multiplies metallic (0 to 1.5) |
| `normal_intensity` | Normal map strength (0.05 to 10) |
| `mul_color` | Multiplies the color |
| `mul_emi` | Multiplies the emitted light (0.04 on dim signs, up to 500 on panels) |
| `RefractionDepthBias` | Unreal's own setting, no visible use here. Left out of the table |

## Main master materials

"Uses" counts how many model parts use it.

| Master | Materials | Uses | For |
|---|---|---|---|
| `Masr_ImpBase` | 311 | 8,143 | Road structures: walls, pillars, undersides |
| `Masb_ImpBase` | 134 | 4,410 | Plain building walls |
| `Masb_ImpWin` | 177 | 3,027 | Buildings with windows drawn on the texture |
| `Masr_ImpMask` | 124 | 1,901 | Fences and other cut-out parts |
| `MaPA_ImpBase` | 23 | 1,745 | Shoulders, curbs, parking area ground |
| `M_NightBuildingA` | 463 | 1,461 | Buildings with fake rooms |
| `Masr_Imptnl` | 59 | 1,082 | Tunnel walls and lamps |
| `MaPA_line` | 4 | 1,066 | Lane lines |
| `Masr_ImpKanban` | 392 | 868 | Signs |
| `Masb_ImpMask` | 31 | 850 | Cut-out parts of buildings |
| `MaPA_mj` | 81 | 828 | Letters and arrows on the road |
| `Masr_MSRoad_Wet` | 2 | 724 | Main asphalt |
| `Masb_ImpTree` | 16 | 640 | Flat trees |
| `MaPA_joint` | 3 | 598 | Expansion joints and hatched areas |

## Transparency

These masters use the alpha of the color texture as a cut-out (visible or not, no half-tones): everything with `Mask`, `Tree` or `Foliage` in the name, `MaPA_line` and `MaPA_mj`. Masters with `MSprite` or `_add` add light over the picture, and the glass ones are translucent.

In `M_NightBuildingA` the alpha is not transparency: see [Buildings](buildings.md).

## Vertex colors

Nearly all road and building models have vertex colors, but on most of them they are plain black (0, 0, 0). We do not know what the shader does with them. Do not multiply the texture by them, or everything turns black.

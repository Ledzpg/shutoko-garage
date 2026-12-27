# Buildings

![Buildings around the C1 at night](images/01-c1-night-buildings.jpg)

There are four kinds, from the most detailed to the simplest.

## 1. Buildings with fake rooms: `M_NightBuildingA`

463 materials, 1,461 uses. These are the buildings near the road. The wall is flat, and the shader draws rooms behind the windows that shift with the point of view (*parallax*). They come from a ready-made pack, `Parallax_Night_Building_Material`.

| Parameter | What it does |
|---|---|
| `Building Tex` | Wall texture. **Alpha 0 is glass, alpha 255 is wall** |
| `Window Mask`, `Lighting Mask` | Which windows are lit, and with what light |
| `Storey Height` | Height of one floor in cm, 165 to 910. The most common are 360, 415 and 350 |
| `Storey Mask Offset`, `Lighting Mask Random Offest` | Vary the lit windows from one building to another (the typo is the game's) |
| `Glass Color` | Nearly always (0.112, 0.140, 0.146), a dark blue-gray |
| `Glass Metallic` | 0 or 0.7 |
| `Light Emissive` | Brightness of the rooms. 50 or 30 on three materials, default on the rest |
| `Lights Overlay Color` | (0.302, 0.219, 0.074), a warm yellow |
| `Interior Repeat_U`, `Interior Scale_Z` | Width and depth of the rooms |
| `Fix UV Index` | Always 2 |

The material name says it all: `Miim_wallw_gray_360A` is a gray wall with 360 cm floors, variant A. Colors: *siro* white, *kuro* black, *aka* red, *ao* blue, *cha* brown, `gray`, `glass`.

**Simple way to imitate it:** where the alpha of `Building Tex` is 0, draw dark glass. Then pick some windows at random, floor by floor, and make them glow in a light yellow.

## 2. Windows on the texture: `Masb_ImpWin`

177 materials, 3,027 uses. The wall comes from `tex_color` and the lit windows from `tex_emi`, nearly always `Tsr_window` or `Tsr_window2` (1024 × 2048). These are mostly black: only a few windows are lit. One repeat covers about 70 m of wall.

## 3. Plain walls: `Masb_ImpBase` and `Masb_ImpMask`

134 materials and 4,410 uses, plus 31 and 850 for the cut-out ones. When there is light, `mul_emi` also gives the tint, for example (80, 100, 100).

## 4. Distant skyline: `Masb_zzImpWin` and `Masb_zzImpBase`

Models starting with `zz_` are the far background. They have their own lighting: `amb_intensity` 0.1 (fixed ambient light) and `vcl_intensity` 0.1 to 0.5 (likely the strength of the vertex colors). They are huge, so give the camera a long view distance.

## Red lights on rooftops: `Masb_KouRed`

The aircraft warning lights.

| | Red (`Misb_KouRed_0`) | White (`Misb_KouWh_0`) |
|---|---|---|
| Uses | 27 | 2 |
| Color | (1.0, 0.0, 0.083) | (1, 1, 1) |
| Blink cycle | 2 s | 1.5 s |
| Brightness near and far | 20 and 0.5 | 20 and 0.5 |
| Reaches the "far" value at | 20,000 cm | 20,000 cm |

![The C1 from above at night, among buildings](images/09-c1-aerial-night.jpg)

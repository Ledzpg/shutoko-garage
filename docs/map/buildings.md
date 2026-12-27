# Buildings

![Buildings around the C1 at night](images/01-c1-night-buildings.jpg)

There are four kinds, from the most detailed to the simplest.

## 1. Buildings with fake rooms: `M_NightBuildingA`

470 materials, 1,473 uses. These are the buildings near the road. The wall is flat, and the shader draws rooms behind the windows that shift with the point of view (*parallax*). They come from a ready-made pack, `Parallax_Night_Building_Material`.

| Parameter | What it does |
|---|---|
| `Building Tex` | Wall texture. **Alpha 0 is glass, alpha 255 is wall** |
| `Window Mask`, `Lighting Mask` | Which windows are lit, and with what light |
| `Storey Height` | Height of one floor in cm, 165 to 910. The most common are 360, 415 and 350 |
| `Storey Mask Offset`, `Lighting Mask Random Offest` | Vary the lit windows from one building to another (the typo is the game's) |
| `Glass Color` | Nearly always (0.112, 0.140, 0.146), a dark blue-gray |
| `Glass Metallic` | 0 or 0.7 |
| `Light Emissive` | Brightness of the rooms. 50 or 30 on three materials, 1 on the rest |
| `Lights Overlay Color` | (0.302, 0.219, 0.074), a warm yellow |
| `Interior Repeat_U`, `Interior Scale_Z` | Width and depth of the rooms |
| `Fix UV Index` | Always 2 |

The material name says it all: `Miim_wallw_gray_360A` is a gray wall with 360 cm floors, variant A. Colors: *siro* white, *kuro* black, *aka* red, *ao* blue, *cha* brown, `gray`, `glass`.

**How the shader does it**, for each point of the wall:

1. `wall` comes from `Window Mask`: 1 is wall, 0 is glass. Everything below only happens on the glass.
2. The floor is counted by **height in the world**, divided by `Storey Height`, not by UV. The position of the building picks a random row of the light mask, so equal buildings do not light the same windows.
3. `Lighting Mask` (`T_LightingMask_08` or `_09`) says whether that window is lit and in what color.
4. The room is a box: the line of sight is followed to the back wall, which shows one of the 16 rooms of `T_Offices_01a` (4 × 4), picked at random. The curtains come from another 4 × 4 picture and are almost transparent (`Curtain Opacity` 0.03).
5. `room = (picture × 3)^1.5`, at most 1, plus `picture alpha × 40`: the alpha marks the fluorescent tubes on the ceiling (*keikoutou*).
6. `emission = room × light mask × (1 − wall) × Light Emissive`.

The glass itself is very smooth (roughness 0, metallic 0.7).

**Simple way to imitate it:** where the alpha of `Building Tex` is 0, draw dark glass. Then pick some windows at random, floor by floor, and make them glow in a light yellow.

## 2. Windows on the texture: `Masb_ImpWin`

177 materials, 3,028 uses. The wall comes from `tex_color` and the lit windows from `tex_emi`, nearly always `Tsr_window` or `Tsr_window2` (1024 × 2048). These are mostly black: only a few windows are lit. One repeat covers about 70 m of wall.

**The two pictures use different UV channels:** `tex_color` and the wall's normal map use the second one, and `tex_emi` the first. With a single channel, the walls come out stretched or with the windows in the wrong place. The models from [`extract_models.py`](scripts/extract_models.py) already say which channel to use.

```
wall      = tex_color alpha                                  1 is wall, 0 is glass
color     = tex_color * mul_color * wall
emission  = tex_emi * mul_emi * 0.5 * (1 - wall)^2           mul_emi is 300 by default
roughness = 0.05 on the glass, 1 on the wall
```

The glass also has a faint reflection of a fixed picture of the surroundings (`env_intensity`, 0.004).

## 3. Plain walls: `Masb_ImpBase` and `Masb_ImpMask`

134 materials and 4,421 uses, plus 32 and 853 for the cut-out ones. When there is light, `mul_emi` also gives the tint, for example (80, 100, 100).

## 4. Distant skyline: `Masb_zzImpWin` and `Masb_zzImpBase`

Models starting with `zz_` are the far background. `Masb_zzImpBase` has its own fixed light, made of `amb_intensity` and the vertex colors times `vcl_intensity`: see [Textures and materials](textures-and-materials.md#vertex-colors). `Masb_zzImpWin` works like `Masb_ImpWin`, two UV channels included: `emission = tex_emi × mul_emi × (1 − wall)`. They are huge, so give the camera a long view distance.

## Red lights on rooftops: `Masb_KouRed`

The aircraft warning lights.

| | Red (`Misb_KouRed_0`) | White (`Misb_KouWh_0`) |
|---|---|---|
| Uses | 27 | 2 |
| Color | (1.0, 0.0, 0.083) | (1, 1, 1) |
| Blink cycle | 2 s | 1.5 s |
| Brightness near and far | 20 and 0.5 | 20 and 0.5 |
| Distance where it reaches the "far" value (`folloff_far`) | 20,000 m | 20,000 m |
| `constant`, `hight` | 3 and −0.2 | 3 and −0.2 |

The light does not switch on and off: it swells and fades. `f` is the position in the cycle, from 0 to 1, and the U of the model shifts it, so the lamps do not all blink together:

```
pulse      = saturate((2 * min(f, 1 - f) - 0.5) * constant + 0.5 + hight)
brightness = max(near * (1 - saturate((distance - start) / (end - start)))^4, far)
```

![The C1 from above at night, among buildings](images/09-c1-aerial-night.jpg)

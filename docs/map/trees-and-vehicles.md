# Trees and vehicles

![The C1 from above by day, with trees](images/10-c1-aerial-day.jpg)

## 3D plants

Placed one by one in [`placements.csv`](data/placements.csv), with their own rotation and scale. There are 16 models from two ready-made packs, all in the low-detail version (`LP`):

| Pack | Models | Pieces | Triangles, all models together |
|---|---|---|---|
| `VOL9_CoyoteBushes` | 6 bushes (`SM_Bush_Set_02...`) | 8,678 | 24,456 |
| `VOL3_Oaks` | 10 trees (`SM_Tree_Set_03...`) | 2,212 | 195,156 |

Most used:

| Model | Pieces | Scale: smallest, typical, largest |
|---|---|---|
| `SM_Bush_Set_02b` | 5,753 | 0.84 / 1.26 / 2.99 |
| `SM_Bush_Set_02c` | 1,927 | 0.79 / 1.31 / 1.75 |
| `SM_Tree_Set_03a` | 1,048 | 0.62 / 1.35 / 2.64 |
| `SM_Bush_Set_02a` | 820 | 0.50 / 0.76 / 3.56 |
| `SM_Tree_Set_03g` | 443 | 0.63 / 1.00 / 1.93 |

Leaves use `MM_Foliage_Master_01a`, with these textures:

| Parameter | Ending | Contents |
|---|---|---|
| `Albedo` | `_ALB` | Color, with the leaf shape in the alpha. Up to 4096 × 4096 |
| `Normal` | `_NRM` | Normal map |
| `RMA` | `_RSA` | Likely roughness, light through the leaf, occlusion |
| `Subsurface` | `TX_Fill_01_ALB` | Color of the light through the leaf |

On the trees, the color is multiplied by (1.2, 1.061, 0.678), which makes the leaves more yellow. The material also has wind settings. Trunks use `MM_MasterMaterial_01a`, with a `_RMA` texture (roughness, metallic, occlusion).

## Flat trees: `Masb_ImpTree`

16 materials, 643 uses. These are pictures of trees on flat sheets, already in place inside the area models, so they are not in [`placements.csv`](data/placements.csv). They fill the parks and the roadside. The shape is in the alpha. Models ending in `gr` hold the ones by the road; *kakiwari* means painted backdrop.

## Parked vehicles

`SM_COM_car_A` (9 pieces, scale 0.9) and eight trucks, `SM_COM_Ytruck_A` to `_H` (34 pieces, scale 1.0 to 1.2). They are very simple, under 5,000 triangles for all nine together, with a drawn-on texture.

In the Daikoku parking area there are also 212 pieces of detailed cars: seven of the game's own cars, with the wheels as separate pieces. Their paint uses the shaders of the player's cars. Our programs only take the color from it (`BaseColor`), without shine or flakes, and the windows come out gray.

![Cars parked at Daikoku](images/18-daikoku-cars-day.jpg)

The simple cars use `MaPA_car_col`:

| Material | `body_color` | Metallic | Roughness |
|---|---|---|---|
| `Misr_PA_car_WH` | (1, 1, 1) | 0.85 | 0.5 |
| `Misr_PA_car_BK` | (0.245, 0.245, 0.245) | 0.85 | 0.3 |
| `Misr_PA_car_BL` | (0, 0, 1) | 0.85 | 0.3 |
| `Misr_PA_car_RD` | (1, 0, 0.084) | 0.85 | 1.0 |

The paint, read from the compiled shader (`Param_light` is 1 and `Param_shadow` 0 unless the material says otherwise):

```
paint = (mask.B + Param_shadow) * body_color * (mask.G * Param_light + body_color)
color = paint + mask.R * (tex_color - paint)
```

`mask` is `Tsr_COM_car_c` and `tex_color` is `Tsr_COM_car`: where the red of the mask is 1 (windows, lamps, plates), the picture shows as it is.

## Water

The sea and the canals use `Ma_mirror`, with the ripples of `Tsr_water_n` and the mask `Tsr_seaemimask`. It is a flat surface that reflects the scene. It has no color texture, so it comes out gray from the extraction: use a dark, very smooth material in its place.

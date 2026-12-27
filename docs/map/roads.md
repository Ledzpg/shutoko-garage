# Roads

![C1 at night, with lane lines and lit signs](images/06-c1-signs-night.jpg)

## What the model names mean

Road models follow `SMsr_<area>_<number>_<part>`. The part, worked out from the materials inside each model:

| Part | Models | Contents |
|---|---|---|
| `r` | 570 | The road itself and the underside of the viaduct |
| `s` | 588 | Shoulders, curbs and ground beside the road |
| `wl`, `wr` | 394, 340 | Left and right walls |
| `wc` | 100 | Central divider |
| `rj` | 329 | Expansion joints |
| `kb` | 254 | Signs and their supports |
| `a` | 245 | Fences and guard rails |
| `p` | 148 | Pillars |
| `br` | 66 | Bridges and footbridges over the road |
| `gr` | 52 | Plants |
| `tnl`, `roof` | 30 | Tunnel structure and ceiling |

## Asphalt

- Nearly all of the road uses one material, **`Misr_road_01`** (722 uses), of the master `Masr_MSRoad_Wet`. The variants `Misr_road_02` to `_04` use `Masr_MSRoad`.
- The textures are fixed inside the master, so they are not in [`materials.csv`](data/materials.csv): `T_Rough_Asphalt_vewncdffw_2K_D` (color), `_N` (normal) and `_ORDp` (R is occlusion, G is roughness), with a wear map (`Tsr_road_01_m` or `Tsr_road_02_m`) and noise on top.
- Average asphalt color: RGB (79, 77, 74).
- One repeat of the texture covers about **6 m** of road.
- The wear map is the parameter *Wadachi*, Japanese for wheel tracks.
- **"Wet" is only a name.** The formula has no water, rain or puddles. What `Masr_MSRoad_Wet` adds to `Masr_MSRoad` is large, soft stains, and a second color picture.
- `Misr_road_red_01` is the red anti-slip surface: the same material showing that second picture, `Tsr_road_red` (`Param_Col` = 1).

### The asphalt formula

`wear` is the *Wadachi* texture, and both noises are read by world position, not by UV:

```
stain     = saturate(noiseB(position / 2 km) * 5 - 2) * (noiseA(position / 20 m) - 0.5)
color     = Albedo * (1 - 0.667 * wear.G) + stain * 0.04
roughness = ORDp.G * wear.G + stain.R * 0.04
occlusion = ORDp.R * wear.B
metallic  = 0            specular = 0.5
```

So the stains have a pattern that repeats every 20 m and come and go over a pattern of 2 km. `Masr_MSRoad` is the same without the stains. Where the wear map has a high green value, the asphalt is darker and rougher; where it is low, lighter and smoother.

## Lane lines

| Material | Use |
|---|---|
| `Misr_line` | Solid white line |
| `Misr_line_br`, `_br_03` | Broken line |
| `Misr_line_y` | Yellow line |

The lines are thin strips of geometry just above the asphalt, **not part of the road texture**. The texture `Tsr_line_c` is 1024 × 64, worn at the edges, with the shape in the alpha. Paint color: about RGB (196, 197, 197). `mul_rough` is 0.47, so paint is shinier than asphalt.

## Letters and arrows

There are 87 materials of the master `MaPA_mj` (*moji* is Japanese for letters), used 848 times. Each one is a 256 × 512 texture, or similar, with the shape in the alpha. **Without the cut-out they show up as black rectangles.** The most used:

| Material | Meaning | Uses |
|---|---|---|
| `Misr_mj_ya_s` | Straight arrow | 136 |
| `Misr_mj_ya_bunki` | Fork arrow | 97 |
| `Misr_mj_deguchi` | 出口, exit | 57 |
| `Misr_mj_honsen` | 本線, main road | 51 |
| `Misr_mj_gouryuucyuui_...` | 合流注意, merge ahead | 57 |

Others name destinations: `wangan`, `ginza`, `haneda`, `kuukou` (airport), `yokoyokodouro`.

## Joints and hatched areas

`Misr_joint_a` and `Misr_joint_b` are the metal joints between viaduct sections. `Misr_zeb_b` is the hatched area before a fork; one repeat covers about 3.3 m.

## Walls and structures

Size of one texture repeat on the most used materials:

| Material | Meters | Use |
|---|---|---|
| `Misr_wal_01` | 3.0 | Concrete side wall |
| `Misr_fence_01` | 2.2 | Sound barrier |
| `Misr_enseki_1` | 2.8 | Curb |
| `Misr_botom_s_01`, `_u_01` | 5.3 and 8.2 | Side and underside of the viaduct |
| `Misr_hashira_kon_01` | 5.8 | Concrete pillar |
| `Misr_jimen_01`, `_03` | 10.0 | Ground |

Useful Japanese in the names: *hashira* pillar, *kon* concrete, *tetsu* iron, *jimen* ground, *enseki* curb, *kanaami* wire mesh, *hodoukyou* footbridge, *saku* railing, *ura* back side.

## Tunnels

Tunnel walls and lamps use `Masr_Imptnl`:

| Parameter | What it does |
|---|---|
| `tex_emi` | Where the surface glows |
| `emi_col` | Color of the glow. `Misr_lamp101` uses (1.0, 0.6, 0.3), orange |
| `Light_Index` | Which brightness to use, from a table shared by all the tunnels (`MPC_Masr_Tnl_emi`) |

The glow is `tex_emi × emi_col × brightness`:

| `Light_Index` | Brightness | | `Light_Index` | Brightness |
|---|---|---|---|---|
| 0 (default) | 1 | | 6 | 40 |
| 1 | 2,000 | | 7 | 80 |
| 2 | 2,500 | | 8 | 30 |
| 3 | 1,000 | | 9 | 150 |
| 4 | 500 | | 10 | 10 |
| 5 | 300 | | | |

Changing one number in that table changes every tunnel that uses it.

The most used lamps are `Misr_lamp201` (383) and `Misr_lamp101` (361). The glowing texture only makes the lamp look lit. The light that falls on the road comes from separate light objects: see [Lighting](lighting.md).

## Collision

The 21 models in `Models/Course/Colli` use `Ma_ColliRoad` and `Ma_ColliWall`. They are invisible in the game.

![Wangan by day, with bushes on the central divider](images/11-wangan-day.jpg)

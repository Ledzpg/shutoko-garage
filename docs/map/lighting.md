# Lighting

![Yokohane under deep orange lights](images/05-yokohane-night.jpg)

The map has **11,796 lights**, and [`lights.csv`](data/lights.csv) has them all, with the final values stored in the map. The position was checked for every one: half of the pole lights are within 11.2 m of the middle of the road, and half of the tunnel lights within 6.2 m.

| Class | Amount | Type | Where |
|---|---|---|---|
| `BP_spLight` | 5,496 | Spot | Poles and facades |
| `BP_tnLight` | 3,914 | Rectangle | Tunnel ceilings |
| `BP_btmLight` | 1,683 | Spot | Low lights, beside or under the road |
| `RectLight` | 403 | Rectangle | Loose lights, set by hand |
| `PointLight`, `SpotLight` | 133 | Point, spot | Loose lights |
| Others (`_K2`, `_c1G`, `lightup_...`) | 167 | Several | One-off sets for a given place |

## Columns of [`lights.csv`](data/lights.csv)

| Column | Meaning |
|---|---|
| `class`, `preset`, `type` | Object, preset and kind of light |
| `x_cm`, `y_cm`, `z_cm`, `pitch`, `yaw`, `roll` | Location and rotation, as in [`placements.csv`](data/placements.csv). The light points along its own +X |
| `intensity`, `unit` | Strength. Candela on all but 15 lights, which use lumens |
| `r`, `g`, `b` | Color, 0 to 255 |
| `temperature_k` | Color temperature. Empty means it is off |
| `radius_cm` | Where the light ends (*Attenuation Radius*) |
| `inner_cone_deg`, `outer_cone_deg` | Spot only: half-angles of the cone |
| `width_cm`, `height_cm`, `barn_door_...` | Rectangle only: size of the lamp and of its side flaps |
| `shown` | When the light is on: see the next section |

These are Unreal's own settings. In Unreal, type them in as they are.

The lights of the parking areas are in [`parking_lights.csv`](data/parking_lights.csv), with the same columns and one more for the area.

## Which lights are on

Not every light in the map is on at the same time. The game decides it when the race loads, by the **shadow quality** chosen in the graphics settings (`sg.ShadowQuality`, where 0 is the lowest):

| `shown` | Lights | What they are |
|---|---|---|
| `always` | 6,015 | Poles, facades and loose lights |
| `shadow quality 1 or more` | 5,597 | Every `BP_tnLight` and `BP_btmLight`: one light per lamp |
| `shadow quality 0` | 116 | A few large lights that stand in for the ones above, in tunnels and under the road |
| `never` | 68 | Saved as off, and nothing we found turns them on |

**Use `always` plus one of the two quality groups, never both**, or tunnels get lit twice.

One set is not in the table: `BP_lightup_4go_dcm`, whose strength goes up and down in an animation.

## Presets

Most lights only store the name of a preset, such as `spLight_OR`, and the values come from three tables in the game (`DT_spLight`, `DT_btmLight`, `DT_tnLight`). The 60 presets are in [`light_presets.csv`](data/light_presets.csv). 

**The value stored in each light is the one that counts.** The presets were applied in the Unreal editor, when the map was made, and the result was saved in every light. The blueprints that read the tables do it only in the editor; in the game they just turn lights on and off. So a mod that changes only the preset table should not change the map: the lights themselves have to change. We compared the two: they match in all the lights whose preset we could identify, except for the flap angle of 3,685 tunnel lights, which is 90 in the table and 88 in the map, the engine's limit. 79 pole lights have no known preset.

The start of the name gives the color:

| Name | Look | Temperature | Color in the table |
|---|---|---|---|
| `spLight_OR` | Orange, the classic C1 | 2,800 K (some 3,500) | 255, 176, 124 |
| `spLight_OR_wn` | Deeper orange, Yokohane | 2,500 K | 255, 168, 89 |
| `spLight_HN`, `spLight_YE` | Yellow | 3,500 K | 255, 200, 89 |
| `spLight_WH` | White | 6,500 K | 255, 255, 255 |
| `spLight_BL` | Cold white | 7,500 K | 185, 215, 255 |
| `spLight_GR` | Greenish, older lamps | off | 215, 255, 245 |

**Color or temperature, never both.** In the presets with a temperature, the lights in the map have pure white as their color, and the tint comes from the temperature alone. The table color only shows up on the lights without a temperature, such as the green ones.

Typical strength: most poles 7,500 to 28,100 cd with a range of 9 to 30 m; tunnel lamps 800 to 1,520 cd with a range of 5.5 to 16 m; low lights 500 to 2,000 cd.

## Which color on which road

The two most used pole presets by road:

| Road | Presets |
|---|---|
| C1 | `spLight_OR_s3`, `spLight_OR` (orange) |
| Yokohane | `spLight_OR_wn`, `spLight_OR_wns` (deep orange) |
| Wangan | `spLight_HN` (yellow), `spLight_BL` and `spLight_OR` (it changes along the way) |
| Route 9 | `spLight_BL_l2`, `spLight_BL` (cold white) |
| Route 11 | `spLight_GR` (greenish), `spLight_OR_ls` and `spLight_WH` |

## Special lights

- **Rainbow Bridge** (`BP_lightup_rainbow`): 26 lights, 18 of them on: 8 spots (255, 243, 244) at 1,000,000 cd, 8 at 80,000 cd and 2 white rectangles at 80,000 cd. The other 8, (245, 255, 230) at 200,000 cd, are off.
- **Tsurumi Tsubasa Bridge** (`BP_lightup_tsubasa`): 16 lights, white (199, 191, 186) at 500,000 cd and green (7, 199, 0) at 700,000 cd.
- **Large stand-in lights** (`BP_tnLight_J2...`, `_C1...`), only on at shadow quality 0: up to 400,000 cd, with ranges of up to 400 m.

## Glows around the lamps

The shine you see around a lamp is not the light itself. It is a sheet facing the camera, in the `SMef_` models, with the master `Maef_MSprite_TownLight`:

| Material | Color | Center brightness |
|---|---|---|
| `Mief_MSprite_RoadLight_red1` | (1.0, 0.442, 0.286) | 20,000 |
| `Mief_MSprite_RoadLight_red` | (1.0, 0.452, 0.198) | 10,000 |
| `Mief_MSprite_RoadLight_YE` | (1.0, 0.587, 0.0) | 15,000 |
| `Mief_MSprite_RoadLight_white` | (0.417, 0.538, 1.0) | 10,000 |
| `Mief_MSprite_RoadLight_WH` | (0.719, 1.0, 0.846) | 20,000 |
| `Mief_MSprite_RoadLight_green` | (0.5, 1.0, 0.875) | 10,000 |
| `Mief_MSprite_TownLight_blue` | (0.656, 0.663, 1.0) | 20,000 |

The glow is `emi_color × center_intensity × shape`, where the shape is the texture with its dark edges cut and smoothed. The `intensity_near` and `intensity_far` of these materials are not used by the shader. They do work in `Maef_MSprite_Chika`, the blinking version, where they set the brightness up close and far away. `Mief_MSprite_Chika2` blinks once per second, but all 42 pieces that use it are saved as invisible in this version.

**If you change the color of a lamp, change its glow as well**, or the two will not match.

## Performance

The lights fade out with distance (`MaxDrawDistance`, with 300 cm of fading). The limit is 100,000 cm on nearly all the spots and 30,000 cm on nearly all the rectangles, tunnels included. With thousands of lights, keep that limit in your rebuild.

![C1 tunnel](images/02-c1-white-tunnel.jpg)

![Rainbow Bridge at night](images/08-rainbow-bridge-night.jpg)

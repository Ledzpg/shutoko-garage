# Sky and weather

**The game takes place only at night.** Every race starts at **23:00**, and the clock does not move. The daytime pictures in these pages come from our own viewer, only to show the scenery better.

## Where it comes from

The sky is the **Ultra Dynamic Sky** plugin, with a few settings changed. Each object builds on the one after it:

- Sky: `BP_CourseSky` → `BP_Sky` → `Ultra_Dynamic_Sky`
- Weather: `BP_CourseWeather` → `BP_Weather` → `Ultra_Dynamic_Weather`

The plugin's own documentation explains each setting.

## Values we read

The main ones. [`sky.csv`](data/sky.csv) has them all.

| Setting | Value | Set in |
|---|---|---|
| Time of Day | 1950 (19:30: the last two digits are hundredths of an hour). Replaced by 23:00 in races | `BP_Sky` |
| Night Brightness | 3.0 | `BP_Sky` |
| Moon Light Intensity | 10.0 | `BP_Sky` |
| Moon Light Color | (0.1, 0.1, 0.1) | `BP_Sky` |
| Moon Glow Intensity | 0.03 | `BP_Sky` |
| Stars Intensity | 1.0 | `BP_Sky` |
| Stars Speed, Twinkle Speed | 0 (the stars stand still) | `BP_Sky` |
| Sun Light Intensity | 30,000, then 130,000 | `BP_Sky`, then `BP_CourseSky` |
| Moon Texture Intensity (Day) | 0.6 | `BP_CourseSky` |
| Sky Light Color Multiplier (Dawn/Dusk) | (5, 5, 5) | `BP_CourseSky` |
| Cloud Coverage | 1.14 | The map |
| Fog | 0.79 | The map |
| Moon Phase | 29.05. Not used in races: the moon follows the date | The map |
| Rayleigh Scattering Color (Night) | (0.035, 0.064, 0.135) | `BP_CourseSky` |
| Night Sky Glow | 0 | `BP_CourseSky` |
| Use Volumetric Fog, Fog Noise Intensity | On, 0.8 | `BP_Sky` |
| Lens Flare Strength (sun) | 0.5 | `BP_Sky` |
| Place and date | 35.68° N, 139.69° E (Tokyo), 22 September 2010. The date is replaced in races | `BP_Sky` |

Where two objects set the same thing, the last one wins. These are the values saved in the sky. At the start of a race the game replaces the hour, the date and the weather, as explained below.

## Hour and date of the races

`BP_RaceGameMode` sets both at the start of each race. The hour is always 23:00. The date comes from a list of 12 nights of 2025, and the game day picks one (day number, remainder of the division by 12):

17 Jan, 15 Feb, 16 Mar, 14 Apr, 5 May, 8 Jun, 11 Jul, 13 Aug, 12 Sep, 3 Oct, 1 Nov, 29 Dec.

The sky places the moon by its real position on that date (`Simulate Real Moon`). All 12 nights are at most about a week from the full moon, so the moon is always half lit or more.

## Weather

**We found no sign of rain in the game.** The plugin can do rain, storms and snow, but the game turned those parts off in `BP_Weather`: rain and snow particles, raindrops, lightning, dust, wind fog and weather sounds. The asphalt formula has no water either, in spite of its name: see [Roads](roads.md). And nobody here has seen it rain while playing.

The weather is drawn once per game day, from three kinds, and does not change during the race:

| Weather | Chance | Cloud Coverage | Fog | Wind |
|---|---|---|---|---|
| `Partly_Cloudy` | 40% | 3.8 | 1 | 2 |
| `Clear_Skies` | 30% | 0 | 0 | 2 |
| `Cloudy` | 30% | 5 | 1 | 2.5 |

Rain and snow are 0 in all three. The plugin's own random weather, by season, is not used in races.

## Exposure and post-processing

**Automatic exposure.** The camera adapts to scenes from 0 to 15 EV (`Exposure Brightness Range`). On top of that, `Curve_ExposureCompensation` keeps dark places dark, instead of letting the camera brighten them until they look like day. It has two points, joined by a smooth curve:

| Average scene brightness | Correction | Effect on the picture |
|---|---|---|
| 0 EV or less | −2 EV | 4 times darker |
| 1 EV | −1.69 EV | 3.2 times darker |
| 2 EV | −1.00 EV | 2 times darker |
| 3 EV | −0.31 EV | 1.24 times darker |
| 4 EV or more | 0 | No change |

**Darker top of the screen.** `PPMI_NDGrad` works like the graduated filter photographers put in front of the lens. We read its formula in the game's compiled shader:

```
t = min(y / GradientEnd, 1)                      y goes from 0 (top of the screen) to 1 (bottom)
color = color * (1 + (1 - t)^GradientCurve * (2^EV - 1))
```

| Value | In the game | Default of the master |
|---|---|---|
| `EV` | −5 | −2 |
| `GradientEnd` | 0.2 | 0.8 |
| `GradientCurve` | 1 | 2 |

So the top edge gets 1/32 of its light, 10% down it gets about half, and from 20% down nothing changes. It follows the screen, not the sky: it darkens a tunnel ceiling too. **It is never turned off.** The sky object creates it at full strength (weight 1), on the road, in the six parking areas and in the garage. We searched about 6,000 of the game's files, with all its blueprints and menus, and the executable: nothing else touches it. Photo mode only adds effects of its own on top.

**Other adjustments** the game turns on in the open road:

| Adjustment | Value |
|---|---|
| Bloom | Convolution, strength 0.75 |
| Film curve | Slope 1.2, toe 0.3, shoulder 0.7 |
| Color fringe at the edges (`SceneFringeIntensity`) | 0.2 |
| Motion blur | 0.2, at most 5% of the screen |
| Exposure speed | 3 to brighten, 1 to darken |
| Local exposure | Highlights 0.8, shadows 0.7 |
| Lumen (reflections and bounced light) | 20,000 cm view and trace distance, final gather quality 2 |

The map also has 33 zones (`PostProcessVolume`), all alike. They let the sky light leak into covered places (`LumenSkylightLeaking` 1), with a 10 m transition.

**Quality levels.** `DT_SkyWeatherScalability` only says which sky and weather objects to create at each level, from 0 to 4. **All five levels use the same ones**: `BP_CourseSky` and `BP_CourseWeather`. The garage and dealer versions of the table also repeat one pair on all levels. One difference we did find is in `BP_Sky`: at level 2, the setting `Sky Mode Scalability Map` picks "2D Dynamic Clouds".

Exposure matters for a rebuild. The lamps run to tens of thousands of candela, so with a fixed exposure the picture will be either black or blown out. Turn on automatic exposure, or adjust it by area: tunnels need much less than open road.

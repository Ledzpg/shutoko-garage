# Sky and weather

## Where it comes from

The sky is the **Ultra Dynamic Sky** plugin, with a few settings changed. Each object builds on the one after it:

- Sky: `BP_CourseSky` → `BP_Sky` → `Ultra_Dynamic_Sky`
- Weather: `BP_CourseWeather` → `BP_Weather` → `Ultra_Dynamic_Weather`

The plugin's own documentation explains each setting.

## Values we read

The main ones. [`sky.csv`](data/sky.csv) has them all.

| Setting | Value | Set in |
|---|---|---|
| Time of Day | 1950 (19:50) | `BP_Sky` |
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
| Moon Phase | 29.05 (almost new moon) | The map |

Where two objects set the same thing, the last one wins. These are the starting values: the game may change them while running, for example for the time of day or the weather.

## Weather

The plugin's presets are in the files: clear, partly cloudy, cloudy, overcast, fog, rain, storm and snow. **We did not confirm which ones the game actually uses.** `BP_CourseWeather` has "Begin Play Weather is Random" turned on.

## Exposure and post-processing

The brightness adjustment uses a curve, `Curve_ExposureCompensation`, and there is a post-processing effect called `PPMI_NDGrad`. `DT_SkyWeatherScalability` holds five quality levels for the sky. We did not decode the values of these three.

Exposure matters for a rebuild. The lamps run to tens of thousands of candela, so with a fixed exposure the picture will be either black or blown out. Turn on automatic exposure, or adjust it by area: tunnels need much less than open road.

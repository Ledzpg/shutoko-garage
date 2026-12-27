# The Shutoko map

Everything we found about the map of Tokyo Xtreme Racer 2025, read from the game files: roads, scenery, textures, materials, signs and lights. The tables, the 3D road and the programs that extract and rebuild the map are here too.

![C1 inner, point 200](images/01-c1-night-buildings.jpg)

*The map rebuilt from the extracted data and drawn by our own program. This is not a game screenshot.*

## The road in 3D

- **[See it in your browser](roads-preview.stl)**: turn it with the mouse. Here every road is 220 m wide and the height is 10 times larger, so that they show from far away.
- **[`roads.obj`](roads.obj)**: the real road, in metres, for Blender and other 3D programs. It is a simple surface, without walls or shoulders. Import it with Forward = Y and Up = Z.

<p align="center"><a href="images/map-top-view.png"><img src="images/map-top-view.png" width="420" alt="The map from above, with each road in its own color"></a></p>

## Pages

1. [Rebuilding the map](rebuilding.md): coordinates, extracting the models, putting everything in place
2. [Textures and materials](textures-and-materials.md): how a surface is built, texture types, master materials
3. [Roads](roads.md): asphalt, lane lines, letters on the road, walls, tunnels
4. [Signs and ads](signs-and-ads.md): road signs, sponsor ads, animated panels
5. [Buildings](buildings.md): fake lit rooms, windows, distant skyline
6. [Trees and vehicles](trees-and-vehicles.md): 3D plants, flat trees, parked vehicles, water
7. [Lighting](lighting.md): every lamp, with position, strength, color, range and when it is on
8. [Sky and weather](sky-and-weather.md): time of day, moon, exposure
9. [File formats](file-formats.md): how to read the values in the game files
10. [Parking areas](parking-areas.md): Daikoku, Tatsumi, Shibaura, Heiwajima (two) and Hakozaki

## Results

<table>
<tr><td width="50%"><a href="images/02-c1-white-tunnel.jpg"><img src="images/02-c1-white-tunnel.jpg" alt="C1 inner, point 2143"></a><br>C1 inner, point 2143</td><td width="50%"><a href="images/03-wangan-orange-tunnel.jpg"><img src="images/03-wangan-orange-tunnel.jpg" alt="Wangan east, point 1980"></a><br>Wangan east, point 1980</td></tr>
<tr><td width="50%"><a href="images/04-tsubasa-bridge-night.jpg"><img src="images/04-tsubasa-bridge-night.jpg" alt="Tsurumi Tsubasa Bridge, Wangan east, point 215"></a><br>Tsurumi Tsubasa Bridge, Wangan east, point 215</td><td width="50%"><a href="images/05-yokohane-night.jpg"><img src="images/05-yokohane-night.jpg" alt="Yokohane north, point 900"></a><br>Yokohane north, point 900</td></tr>
<tr><td width="50%"><a href="images/06-c1-signs-night.jpg"><img src="images/06-c1-signs-night.jpg" alt="C1 outer, point 1500, night"></a><br>C1 outer, point 1500, night</td><td width="50%"><a href="images/07-c1-signs-day.jpg"><img src="images/07-c1-signs-day.jpg" alt="C1 outer, point 1500, day"></a><br>C1 outer, point 1500, day</td></tr>
<tr><td width="50%"><a href="images/08-rainbow-bridge-night.jpg"><img src="images/08-rainbow-bridge-night.jpg" alt="Rainbow Bridge, from the water"></a><br>Rainbow Bridge, from the water</td><td width="50%"><a href="images/09-c1-aerial-night.jpg"><img src="images/09-c1-aerial-night.jpg" alt="Above the C1, near point 1200, night"></a><br>Above the C1, near point 1200, night</td></tr>
<tr><td width="50%"><a href="images/10-c1-aerial-day.jpg"><img src="images/10-c1-aerial-day.jpg" alt="Above the C1, near point 1200, day"></a><br>Above the C1, near point 1200, day</td><td width="50%"><a href="images/11-wangan-day.jpg"><img src="images/11-wangan-day.jpg" alt="Wangan west, point 2800"></a><br>Wangan west, point 2800</td></tr>
<tr><td width="50%"><a href="images/12-wangan-dark-tunnel.jpg"><img src="images/12-wangan-dark-tunnel.jpg" alt="Wangan east, point 4650"></a><br>Wangan east, point 4650</td><td width="50%"><a href="images/13-c1-underpass-night.jpg"><img src="images/13-c1-underpass-night.jpg" alt="C1 inner, point 700"></a><br>C1 inner, point 700</td></tr>
<tr><td width="50%"><a href="images/14-daikoku-parking-night.jpg"><img src="images/14-daikoku-parking-night.jpg" alt="Daikoku parking area"></a><br>Daikoku parking area</td><td width="50%"><a href="images/15-tatsumi-parking-night.jpg"><img src="images/15-tatsumi-parking-night.jpg" alt="Tatsumi parking area"></a><br>Tatsumi parking area</td></tr>
<tr><td width="50%"><a href="images/16-hakozaki-parking-night.jpg"><img src="images/16-hakozaki-parking-night.jpg" alt="Hakozaki parking area"></a><br>Hakozaki parking area</td><td width="50%"><a href="images/17-tokyo-tower-night.jpg"><img src="images/17-tokyo-tower-night.jpg" alt="Tokyo Tower"></a><br>Tokyo Tower</td></tr>
<tr><td width="50%"><a href="images/18-daikoku-cars-day.jpg"><img src="images/18-daikoku-cars-day.jpg" alt="Cars parked at Daikoku"></a><br>Cars parked at Daikoku</td><td width="50%"><a href="images/19-shibaura-parking-night.jpg"><img src="images/19-shibaura-parking-night.jpg" alt="Shibaura parking area"></a><br>Shibaura parking area</td></tr>
<tr><td width="50%"><a href="images/20-heiwa-parking-night.jpg"><img src="images/20-heiwa-parking-night.jpg" alt="Heiwajima parking area (lower)"></a><br>Heiwajima parking area (lower)</td><td width="50%"><a href="images/21-heiwa-upper-parking-night.jpg"><img src="images/21-heiwa-upper-parking-night.jpg" alt="Heiwajima parking area (upper)"></a><br>Heiwajima parking area (upper)</td></tr>
</table>

Shapes, textures, positions and lamps come from the game. Lit windows, sky, haze, water, exposure and glow are our approximation. Shadows, reflections and moving cars are missing. The game itself takes place only at night; the daytime pictures are there to show the scenery better. Point numbers count the rows of each route in [`routes.csv`](data/routes.csv), starting from 0.

## Data

| Table | Contents |
| :--- | :--- |
| [`segments.csv`](data/segments.csv) | The 372 road segments: area, length, width and what comes next |
| [`lines.csv`](data/lines.csv) | The 186,940 points of the road lines |
| [`routes.csv`](data/routes.csv) | 8 joined routes, with curvature, slope and bank every 5 m |
| [`placements.csv`](data/placements.csv) | The 15,415 scenery pieces: model, location, rotation, scale, changed materials |
| [`models.csv`](data/models.csv) | The 4,472 models used |
| [`points.csv`](data/points.csv) | 11,350 points: lights, race starts, obstacles, lane closures |
| [`lights.csv`](data/lights.csv) | The 11,796 lights: color, strength, cone, range and when each one is on |
| [`parking_pieces.csv`](data/parking_pieces.csv) | The 5,964 pieces of the six parking areas |
| [`parking_lights.csv`](data/parking_lights.csv) | The 1,102 lights of the parking areas |
| [`light_presets.csv`](data/light_presets.csv) | The 60 light presets |
| [`materials.csv`](data/materials.csv) | The 2,326 materials: master, numbers, colors, textures |
| [`textures.csv`](data/textures.csv) | The 2,425 textures: format and size (not the pictures) |
| [`masters.csv`](data/masters.csv) | The starting values of the master materials |
| [`object_pieces.csv`](data/object_pieces.csv) | 162 pieces set inside blueprints: roadwork barriers and speed cameras |
| [`sky.csv`](data/sky.csv) | Sky, hour and dates of the races, weather, exposure and post-processing |

## Programs

They need Python 3 and your own copy of the game. [Rebuilding the map](rebuilding.md) explains how to use them.

| Program | What it does |
| :--- | :--- |
| [`extract_models.py`](scripts/extract_models.py) | Extracts the models (`.glb`) and textures (`.png`) from your copy of the game |
| [`extract_map_data.py`](scripts/extract_map_data.py) | Reads the map and writes every table above |
| [`read_blueprints.py`](scripts/read_blueprints.py) | Used by the one above: reads the values stored in blueprints |
| [`make_road_obj.py`](scripts/make_road_obj.py) | Turns the road lines into the 3D road |
| [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) | Puts every model in place, in Blender |
| [`render_preview.py`](scripts/render_preview.py) | Draws pictures like the ones on this page |
| [`draw_top_view.py`](scripts/draw_top_view.py) | Draws the map seen from above |

## How sure we are

- Unless a page says otherwise, the numbers were read from the files. "Likely" means we worked it out from names and averages.
- A material only stores what is different from its parent. When a number is missing, the default of the master material applies: it is in [`masters.csv`](data/masters.csv).
- The formulas were read from the game's compiled shaders.
- `rebuild_in_blender.py` **has not been run inside Blender yet**. Start with a small area.
- The data comes from the December 2026 version of the game. An update may change it.

**Not included:** the game's model and texture files, and its encryption key, which the programs that open the game need. This is fan-made reference material. The game and the artwork in the pictures belong to their owners.

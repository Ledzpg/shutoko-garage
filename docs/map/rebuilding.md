# Rebuilding the map

How the data is organised, how to extract the models from your own copy of the game and how to put everything in place. The tables, programs and [`roads.obj`](roads.obj) are in this folder: [map](README.md).

## Coordinates

The game is made in Unreal Engine 5. Everything shares the same origin and axes:

- **+X is east, +Y is south and +Z is up.** Y grows towards the south, the opposite of the usual.
- **Watch the units:** [`lines.csv`](data/lines.csv) and [`routes.csv`](data/routes.csv) are in **metres**. [`placements.csv`](data/placements.csv) and [`points.csv`](data/points.csv) are in **centimetres**, as in Unreal.
- Rotations are in degrees: `pitch` (around Y), `yaw` (around Z) and `roll` (around X), like Unreal's Rotator.

The map is about 14 km from east to west and 24 km from north to south.

For programs where Y grows towards the north, such as Blender:

```
x = x_cm / 100
y = -y_cm / 100
z = z_cm / 100
```

The rotation changes too. The full conversion is in the `blender_matrix` function, in [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py).

## How the road lines work

Each segment has **5 parallel lines**, numbered 0 to 4 from left to right in the direction of traffic. Line 2 is the centre, and lines 0 and 4 are the outer ones. On most of the road, lines 1 and 3 are about 3.5 m from the centre.

All the lines of a segment have the same number of points, about 5 m apart. Point 10 of line 0 sits beside point 10 of line 4. So to build the surface, just connect the points that have the same number. The height difference between lines 0 and 4 gives the bank.

The `next` column of [`segments.csv`](data/segments.csv) lists the segments that start less than 6 m from the end of that one. When there is more than one, the road splits. We calculated these links; they do not come ready-made from the game.

The start of the name tells you the road:

| Start | Road |
|---|---|
| `cS_`, `cU_` | C1, inner and outer |
| `WE_`, `WW_` | Wangan, east and west |
| `HN`, `HK` | Yokohane, north and south |
| `9N_`, `9K_` | Route 9, north and south |
| `11N_`, `11K_` | Route 11, north and south |
| `ON_` | On-ramps |
| with `inPA` or `outPA` | Parking area (PA) entrances and exits |
| others | Connectors between roads |

In [`routes.csv`](data/routes.csv), curvature is 1 ÷ radius: 0.01 is a corner with a 100 m radius. Positive curvature is a right-hand corner, and positive bank slopes down to the right. The parts of Wangan and Yokohane with a radius of 15 to 50 m are joins between lines, not real corners.

## How the scenery works

In the game, the map is called `L_Shutoko_WP` and is split into 1,453 blocks, loaded as the car moves. [`placements.csv`](data/placements.csv) already joins them all.

There are two kinds of piece:

- **Roads, tunnels, walls and nearly all the buildings (4,421 pieces).** Location and rotation are zero and scale is 1, because the model was already built in its final coordinates. **Import it and do not move it.** If one of these models looks "far from the origin", that is correct.
- **Trees, bushes, parked vehicles and other repeated pieces (10,994 pieces).** The model sits near the origin and is repeated many times. Use the location, rotation and scale of each row.

A third kind is in a table of its own, [`object_pieces.csv`](data/object_pieces.csv): 162 pieces whose model is set inside a blueprint. The `shown` column tells when each one appears:

| `shown` | Pieces | What they are |
|---|---|---|
| `always` | 80 | Barriers with arrows at the forks, and two speed cameras |
| `only when driving the wrong way` | 57 | "Go back" barriers. They blink once per second |
| `while the area beyond is closed` | 25 | Roadwork barriers in front of areas you have not opened yet |

[`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) places the `always` ones. To see the others, add their text to `SHOWN` at the top of the file.

The map also has 60 pieces saved as invisible, such as helpers for effects and collision. They are not in the table. Another 3, in the folder `Models/Course/Colli`, are **collision** walls that you do not see in the game either. Leave them out of the picture: [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) already skips them.

Name prefixes, from what we observed: `SMsr_` roads and structures, `SMsb_` buildings, `SMef_` lights and effects, `SM_Tree` and `SM_Bush` plants.

## The parking areas (PA)

Each parking area is a small map of its own, with its own copy of the surroundings. [`parking_pieces.csv`](data/parking_pieces.csv) has the pieces and [`parking_lights.csv`](data/parking_lights.csv) the lights:

| `area` | Pieces | Models | Lights | Coordinates |
|---|---|---|---|---|
| `daikoku` | 766 | 287 | 425 | The same as the expressway |
| `tatsumi` | 213 | 177 | 198 | The same |
| `shibaura` | 207 | 185 | 118 | The same |
| `heiwa` | 4,277 | 294 | 76 | The same |
| `heiwaUP` | 395 | 266 | 143 | The same |
| `hakozaki` | 106 | 21 | 142 | **Its own origin** |

Most of the pieces of `heiwa` are copies of grass and bushes. In Daikoku, 212 pieces are parked cars and their wheels.

**Do not load a parking area on top of the expressway:** much of the scenery is the same in both and would be doubled. Set `AREA = "daikoku"` in [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py), or use `--area daikoku` in [`render_preview.py`](scripts/render_preview.py), to see one by itself.

Not included: the people, the cars that appear in cutscenes, 35 shadow stains under the cars of Daikoku, one plain cube and two trucks saved without a model.

![Daikoku parking area](images/14-daikoku-parking-night.jpg)

## How to rebuild the map

### Roads only

Import [`roads.obj`](roads.obj) into Blender with **Forward = Y** and **Up = Z**. Each segment becomes an object with its own name. The model is simple: it has no walls or shoulders, and segments overlap where roads meet.

### Full scenery

1. **Extract the models and textures**, as explained in the next section.
2. **Start with a small part.** The script comes with the filter `^SMsr_c1_00`, which picks one part of the C1.
3. **Open [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) in Blender**, set the two folders at the top and run it. At the end it lists the models it could not find.
4. **Check it against the road lines.** Import [`roads.obj`](roads.obj) as well: the scenery road should land on top of it. If it is mirrored, Y was not flipped. If it is 100 times too big or too small, the units are mixed up.
5. Change the filter to `""` for the whole map. There are thousands of models, so doing one area at a time may work better.

### In Unreal Engine

Use the numbers in [`placements.csv`](data/placements.csv) without converting them: Location in centimetres, Rotation (Pitch, Yaw, Roll) and Scale.

## Extracting the models and textures

[`extract_models.py`](scripts/extract_models.py) does everything: it opens the game archives, converts the 4,667 models of the map to `.glb` (4,472 of the scenery, 9 barriers and cameras, and 186 only used in the parking areas), plus 24 versions of them with [other materials](textures-and-materials.md#materials-changed-on-single-pieces), and saves the textures they use as `.png`. The game files are only read, never changed.

### What you need

| Item | Notes |
|---|---|
| The game, installed | Close it before you start |
| [Python 3](https://www.python.org/downloads/) | Tested with 3.14 |
| numpy and Pillow | `pip install numpy pillow` |
| [retoc](https://github.com/trumank/retoc/releases) | Opens Unreal Engine 5 archives. Tested with 0.1.5. Put `retoc.exe` in the `scripts` folder |
| `oo2core_9_win64.dll` | The Oodle decompression library. retoc downloads it by itself. If it reports that Oodle is missing, put a copy next to `retoc.exe` |
| The game's AES key | The archives are encrypted. The key is **not included**: you need to find it from your own copy of the game. It is `0x` followed by 64 hexadecimal digits. Save it in `scripts/aes.txt`, with nothing else in the file, and do not share that file |
| Disk space | About 13 GB: 12 GB of game files, 600 MB of models and 650 MB of textures |

### How to run

In PowerShell, inside the `scripts` folder (change the game path if yours is different):

```powershell
pip install numpy pillow
python extract_models.py --paks "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks" --out "C:\shutoko-export"
```

It took about 2 minutes on a 16-thread computer with an SSD. The result:

| Folder | Contents |
|---|---|
| `models` | The models as `.glb`, in the same folders the game uses (the `package` column of [`models.csv`](data/models.csv)) |
| `textures` | The textures as `.png` |
| `game-files` | The original files taken out of the archives. You can delete this folder at the end; it is only needed to convert again |

Keep `models` and `textures` side by side: the models look for the pictures there.

Useful options:

- `--only "^SMsr_c1_00"` converts only the models whose name matches.
- `--skip-extract` converts again without opening the game archives.
- `--workers 4` uses fewer processes, if the computer gets slow.

### What comes out

- **Models:** highest level of detail, normals, up to two UV channels and one material per part. The `.glb` files are already in metres and with the axes converted, so **do not apply the conversion from "Coordinates" to them**. [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) expects exactly this.
- **Materials:** color, normal map and, where there is one, the light texture (`tex_emi`), which makes parts such as lit windows glow. The game's materials do much more than that (lit rooms inside buildings, animated signs, signs that reflect the headlights), so the look will not be identical. The formulas are in the page of each subject.
- **Other textures:** each material in the `.glb` keeps, under `extras`, the name of the original master material and the list of all its textures, including the ones not used, such as `tex_other`. The original files are in `game-files`.
- **Normal maps** are saved in the glTF/OpenGL style: green flipped and blue calculated. To use them in Unreal again, flip green back.
- Light glows (`Mief_...`) and a few plain-color materials have no texture and come out grey.

### Problems

| What happens | What to do |
|---|---|
| `retoc failed` or an encryption error | The key is wrong or incomplete, or a game update changed it |
| Error about Oodle | Put `oo2core_9_win64.dll` next to `retoc.exe` |
| `not in the game files` | A game update may have moved or removed that model |
| `FAILED` lines | That file could not be converted; the others are still saved |

## Reading the tables again

[`extract_map_data.py`](scripts/extract_map_data.py) reads the map from the game files and writes every table of the `data` folder. Use it after a game update, or to see how each value is read. Run [`extract_models.py`](scripts/extract_models.py) first, with the same `--out` folder:

```powershell
python extract_map_data.py --paks "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks" --out "C:\shutoko-export"
```

The tables go to `C:\shutoko-export\data`. It took about a minute here. How the values are stored is in [File formats](file-formats.md).

## Drawing pictures without a 3D program

[`render_preview.py`](scripts/render_preview.py) made the pictures of these pages. It needs the extracted models:

```powershell
pip install numba
python render_preview.py --export "C:\shutoko-export" --route "C1 inner" --point 200 out.png
```

Add `--day` for daylight, `--list` to see the routes, or `--camera X Y Z --target X Y Z` to look from anywhere, in metres. Add `--area tatsumi` to the camera to draw a parking area. Shapes, textures, positions and lamps come from the game. Lit windows, sky, haze, water, exposure and glow are our approximation. Shadows and reflections are missing. The game has no daytime: `--day` is only for looking at the scenery.

## Points

[`points.csv`](data/points.csv) has pole and facade lights (`BP_spLight`), tunnel lights (`BP_tnLight`) and low lights (`BP_btmLight`), 42 race starts (`BP_RaceStart`), 49 obstacle starts (`BP_ObstacleStartPoint`) and lane closures (`BP_stop...` and `BP_CBO_...`). There are also 8 traffic jam starts, a feature that seems to be disabled in the game.

The color, strength and range of each light are in [`lights.csv`](data/lights.csv), explained in [Lighting](lighting.md). That file has more rows, because it lists each lamp, including the loose ones.

## What was checked and what is missing

Checked:

- Three scenery models and one tree were opened for comparison. The two road pieces landed about 3 m from the road lines without being moved, and the tree is built near the origin.
- The rotations of the tunnel lights follow the direction of the road, which confirms the direction of `yaw`.
- The Blender conversion was tested with 500 random rotations.
- [`extract_models.py`](scripts/extract_models.py) was run from start to finish on the Steam version: 4,539 models and all their textures, with no failures. The models of the parking areas were converted later, also with no failures.
- 18 pictures of the rebuilt map were drawn with the extracted models, [`placements.csv`](data/placements.csv) and [`lights.csv`](data/lights.csv). Roads, signs, buildings and trees were in place, and the signs were readable, not mirrored.
- [`extract_map_data.py`](scripts/extract_map_data.py) was run from start to finish on the Steam version. It gave the same tables that are in the `data` folder.

Missing or not tested:

- **[`rebuild_in_blender.py`](scripts/rebuild_in_blender.py) has not been run inside Blender.** Its steps were tested with a stand-in for Blender, and the positions with our own viewer, so start with a small area.

The data comes from the December 2026 version of the game. An update may change the map. This is fan-made reference material; the game and its models belong to their owners.

# Parking areas (PA)

The map has six parking areas. Each one is a small map of its own, with its own copy of the surroundings. [`parking_pieces.csv`](data/parking_pieces.csv) has the pieces and [`parking_lights.csv`](data/parking_lights.csv) the lights.

## The six areas

| Name | `area` | Pieces | Models | Lights | Coordinates |
|---|---|---|---|---|---|
| Daikoku | `daikoku` | 766 | 287 | 425 | The same as the expressway |
| Tatsumi | `tatsumi` | 213 | 177 | 198 | The same as the expressway |
| Shibaura | `shibaura` | 207 | 185 | 118 | The same as the expressway |
| Heiwajima (lower) | `heiwa` | 4,277 | 294 | 76 | The same as the expressway |
| Heiwajima (upper) | `heiwaUP` | 395 | 266 | 143 | The same as the expressway |
| Hakozaki | `hakozaki` | 106 | 21 | 142 | **Its own origin** |

**Do not load a parking area on top of the expressway:** much of the scenery is the same in both and would be doubled. To see one by itself, set `AREA = "daikoku"` in [`rebuild_in_blender.py`](scripts/rebuild_in_blender.py), or use `--area daikoku` in [`render_preview.py`](scripts/render_preview.py). [Rebuilding the map](rebuilding.md) explains both programs.

### Daikoku

![Daikoku](images/14-daikoku-parking-night.jpg)

The largest one, under the ramps of the junction, around the lit tower. 212 pieces are parked cars and their wheels: they are described in [Trees and vehicles](trees-and-vehicles.md). The lamps are mostly white, 6,500 and 7,500 K. 51 of the 425 lights never turn on.

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area daikoku --camera -5830 -14070 14 --target -5890 -14005 3 daikoku.jpg
```

### Tatsumi

![Tatsumi](images/15-tatsumi-parking-night.jpg)

Next to the expressway, with a view of the city. Most lamps are warm, 2,800 K. 4 of the 198 lights never turn on.

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area tatsumi --camera 5830 4590 34 --target 5880 4650 24 tatsumi.jpg
```

### Shibaura

![Shibaura](images/19-shibaura-parking-night.jpg)

A narrow strip under the elevated road. About half of the lights are slightly green (215, 255, 245).

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area shibaura --camera 1090 4625 28 --target 1100 4700 25 shibaura.jpg
```

### Heiwajima (lower)

![Heiwajima (lower)](images/20-heiwa-parking-night.jpg)

A row of spaces between two roadways. Most of its 4,277 pieces are copies of grass and bushes. Most lamps are orange, 2,500 K.

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area heiwa --camera -150 -1400 34 --target -141 -1470 12 heiwa.jpg
```

### Heiwajima (upper)

![Heiwajima (upper)](images/21-heiwa-upper-parking-night.jpg)

About 6 m above the lower one, with a building across the road and its own ground. Most lamps are orange, 2,500 K. 2 of the 143 lights never turn on.

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area heiwaUP --camera -240 -1300 26 --target -205 -1360 14 heiwaUP.jpg
```

### Hakozaki

![Hakozaki](images/16-hakozaki-parking-night.jpg)

Indoors, with 82 ceiling lamp models and white light. It is the only one with its own origin: its coordinates start near (0, 0), so they do not tell where it is on the expressway.

To draw this view:

```
python render_preview.py --export C:/shutoko-export --area hakozaki --camera -16 -14 1.7 --target 4 4 1.3 hakozaki.jpg
```

## Entrances and exits

The roads that lead in and out are part of the expressway, in [`segments.csv`](data/segments.csv) and [`lines.csv`](data/lines.csv), with the area "PA entrance or exit":

| Parking area | Entrance | Exit |
|---|---|---|
| Daikoku | `DK_inPA_daikoku`, `DN_inPA_daikoku` | `DK_outPA_daikoku`, `DN_outPA_daikoku` |
| Tatsumi | `9N_inPA_tatsumi` | `9N_outPA_tatsumi` |
| Shibaura | `11N_inPA_shibaura` | `11N_outPA_shibaura` |
| Heiwajima (lower) | `HK1_inPA_heiwa` | `HK1_outPA_heiwa` |
| Heiwajima (upper) | `HN2_inPA_heiwa` | `HN2_outPA_heiwa` |
| Hakozaki | `9K_inPA_hakozaki`, `9N_inPA_hakozaki` | `6K_outPA_hakozaki`, `6N_outPA_hakozaki` |

Two more have entrance and exit roads but no parking area map among the six: Daishi (`HK2_inPA_daishi`, `HK2_outPA_daishi`) and Ooi (`WW_inPA_ooi`, `WW_outPA_ooi`). In Ooi, the entrance leads straight to the exit.

## What is not included

The people, the cars that appear in cutscenes, 35 shadow stains under the cars of Daikoku, one plain cube and two trucks saved without a model.

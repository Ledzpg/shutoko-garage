# File formats

For anyone who wants to read values the tables do not have. [`extract_models.py`](scripts/extract_models.py) reads models, materials and textures, and [`extract_map_data.py`](scripts/extract_map_data.py) reads the roads, positions, lights and sky. Both are working examples of what is explained here.

The files are Unreal Engine 5 packages with *unversioned properties*: they store the number of each property, not its name.

## The property header

It comes before the values, in blocks of 2 bytes:

| Bits | Meaning |
|---|---|
| 0 to 6 | How many properties to skip |
| 7 | Some of the values in this block are zero |
| 8 | Last block |
| 9 to 15 | How many properties come in a row |

If any block has bit 7 on, a mask follows the header, with one bit per property of those blocks. A bit set to 1 means the value is zero and **is not stored**. The mask takes 1 byte for up to 8 properties, 2 bytes for up to 16, and 4 bytes per group of 32 beyond that.

Properties are counted from the most specific class to the most basic one.

## Material instances

Three lists, in this order: numbers, colors and textures. Each one starts with an `int32` count. Each item has:

1. a header, `00 07`, or `80 07` plus a mask;
2. the parameter name: its own `00 07` header, name index (`int32`), number (`int32`), type (1 byte) and layer index (`int32`, usually −1);
3. the value: `float` for numbers, 4 `float` for colors, `int32` for the reference to a texture;
4. a 16-byte identifier, which can be ignored.

A list of colors with a single item looks a lot like a list of numbers. Check whether the fourth value is 1.0.

## Light preset tables

After the table header comes the number of rows (`int32`). Each row has the name (index and number, two `int32`), the property header, the mask if there is one, and the values in this order:

| Table | Fields |
|---|---|
| `DT_spLight`, `DT_btmLight` | intensity, color (B, G, R, A), range, inner cone, outer cone, use temperature (1 byte), temperature |
| `DT_tnLight` | intensity, color (B, G, R, A), range, width, height, flap angle, flap length, use temperature (1 byte), temperature |

All fields are `int32` except the color (4 bytes) and "use temperature".

## Curves

`Curve_ExposureCompensation` has the headers `00 03` and `00 03`, the number of points (`int32`) and 27 bytes per point: interpolation mode, tangent mode and weight mode (1 byte each; mode 2 is cubic), then 6 `float`: time, value, arrive tangent and its weight, leave tangent and its weight.

## Blueprints

A blueprint numbers its own variables first and then those of the ones it builds on, back to the engine. Their names and types are in the `BlueprintGeneratedClass` export, as a count followed by one record per variable. [`read_blueprints.py`](scripts/read_blueprints.py) reads that list first and then the values, which are in the `Default__` export. Two details that break a reader: maps store a list of removed keys before the real ones, and inside lists and maps an enumeration is stored as a name (8 bytes) instead of 1 byte.

The order of Unreal's own structures is not in the archives. The one for post-processing is in [`post_process_fields.txt`](scripts/post_process_fields.txt).

## Master materials

The `Material` export has the names of the parameters in groups (numbers, colors, two kinds of vector, textures and others), and then the starting values in the same order. `master_defaults`, in [`extract_map_data.py`](scripts/extract_map_data.py), reads the numbers, the colors and the textures.

## Compiled shaders

They are not in the material, but in the `ShaderArchive-...ushaderbytecode` libraries, which retoc extracts when `--no-shaders` is not used. The `.assetinfo.json` file next to each one tells which shader map belongs to each material. Microsoft's `fxc.exe`, from the Windows SDK, turns the `PCD3D_SM5` version into readable instructions (`/dumpbin`).

## Lights in the map

Number of the main properties in each light component:

| Property | Spot | Rectangle | Point |
|---|---|---|---|
| Inner and outer cone | 0, 1 | | |
| Width, height | | 0, 1 | |
| Flap angle, length | | 2, 3 | |
| Intensity unit | 7 | 9 | 5 |
| Attenuation radius | 10 | 12 | 8 |
| Temperature | 12 | 14 | 10 |
| Maximum distance, fade | 13, 14 | 15, 16 | 11, 12 |
| Use temperature | 15 | 17 | 13 |
| Intensity | 54 | 56 | 52 |
| Color (B, G, R, A) | 55 | 57 | 53 |
| Specular scale | 19 | 21 | 17 |
| Affects the world | 56 | 58 | 54 |
| Object it is attached to (`int32`) | 73 | 75 | 71 |
| Location, rotation, scale | 77, 78, 79 | 79, 80, 81 | 75, 76, 77 |
| Visible | 85 | 87 | 83 |
| Hidden in the game | 91 | 93 | 89 |

Unit: 1 is candela and 2 is lumens. These numbers are for this version of the game; an engine update changes them. What the map does not store comes from the light's blueprint.

The location is relative to the object the light is attached to, so follow the chain and add them up. A light is off when "visible" or "affects the world" is 0.

## Pieces in the map

In a `StaticMeshComponent`, 4 is the model, 42 the changed materials (how many, then one reference per slot, 0 where nothing changes), 157 the object it is attached to, 161, 162 and 163 the location, rotation and scale, 169 "visible" and 175 "hidden in the game". Grass and bushes painted in the editor are `FoliageInstancedStaticMeshComponent`: the model is property 39, and all the copies are in one list, with the size of each item (128), the count and one 4 × 4 matrix of `double` per copy.

## Textures

The biggest version of the picture may be outside the `.uasset`: in `.ubulk` or, for the very large ones, in `.uptnl`.

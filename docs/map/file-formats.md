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
| Location, rotation | 77, 78 | 79, 80 | 75, 76 |

Unit: 1 is candela and 2 is lumens. These numbers are for this version of the game; an engine update changes them. What the map does not store comes from the light's blueprint.

## Textures

The biggest version of the picture may be outside the `.uasset`: in `.ubulk` or, for the very large ones, in `.uptnl`.

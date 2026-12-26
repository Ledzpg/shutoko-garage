# Extracting the opponents' car textures from Tokyo Xtreme Racer (2025)

[Versão em português](extracting-car-textures.pt-BR.md)

How to get the paint jobs (liveries) and the other textures of the opponents' cars out of the PC version of the game, as PNG files.

The steps were run on the Steam version in December 2026, on Windows 10, with retoc 0.1.5, Python 3 and Pillow. They extracted 669 files from 81 cars with no errors. A game update can change paths or the encryption key.

The game files are only read, never changed. The textures belong to the game's publisher, so keep them for personal use and mods, and do not republish them as your own.

## Quick summary

1. Get `retoc.exe` and the game's AES key.
2. Extract the texture folders of the cars you want with `retoc to-legacy`.
3. Convert the result to PNG with the script in this guide.
4. Look for `*_CusVinyl.png`: that is the livery.
5. To put an edited picture back into the game, see section 7.

## 1. What you need

| Item | Notes |
|---|---|
| The game, installed | About 10 GB of game archives are read. Close the game first. |
| [retoc](https://github.com/trumank/retoc/releases) | Command-line tool that reads Unreal Engine 5 archives (`.utoc` / `.ucas`). This guide used version 0.1.5. |
| `oo2core_9_win64.dll` | The Oodle decompression library. retoc 0.1.5 has a download address for it built in. If it reports that Oodle is missing, put a copy of the file next to `retoc.exe`. |
| The AES key of the game | The archives are encrypted. The key is **not included here**: you need to find it from your own copy of the game. It is a 256-bit key, written as `0x` followed by 64 hexadecimal digits. |
| [Python 3](https://www.python.org/downloads/) and Pillow | Only for converting to PNG. Install Pillow with `pip install pillow`. |
| Disk space | About 2.4 GB for the extracted files of all 81 cars, plus the PNG files. |

Make a working folder, for example `C:\txr`, and put `retoc.exe` in it. Save the key in a text file called `aes.txt` in the same folder, with nothing else in it. Do not post that file or screenshots that show the key.

## 2. Where the textures are

The archives are in the `Paks` folder of the game:

```
<Steam library>\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks
```

Inside them, each car has its own folder. Most opponents' cars are under `Body/Custom`; a few are under `Body/Demo`, `Body/OtherCar` or a maker's folder:

```
TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Body/Custom/<CAR>/Textures/
TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Wheel/Custom/<CAR>/Textures/
```

`<CAR>` is the internal code from the table in section 6. For example, `VMGCuKH` is the car of GOLDEN HANNYA.

To list every file that exists, without extracting anything (PowerShell):

```powershell
cd C:\txr
$paks = "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks"
$key = (Get-Content aes.txt -Raw).Trim()
.\retoc.exe -a $key list "$paks\pakchunk0-Windows.utoc" | Select-String "Car/Body/Custom" | Out-File list.txt
```

Change `$paks` if your Steam library is somewhere else.

## 3. Extract

### One or a few cars

Open PowerShell and run, changing the codes in `$cars`:

```powershell
cd C:\txr
$paks = "C:\Program Files (x86)\Steam\steamapps\common\TokyoXtremeRacer\TokyoXtremeRacer\Content\Paks"
$key = (Get-Content aes.txt -Raw).Trim()
$cars = "BCNR33CuSI2", "VMGCuKH"
$filter = $cars | ForEach-Object { "-f"; "/$_/Textures/" }
.\retoc.exe -a $key to-legacy --version UE5_6 --no-shaders --no-script-objects @filter $paks extracted
```

### All the opponents' cars

Use the same commands with this list:

```powershell
$cars = @(
  "AE86LCuGA", "AE86LCuRM", "AE86TCuRG", "AP1CuRW", "BCNR33CuSI", "BCNR33CuSI2",
  "BK3PCuPG", "BNR32CuCM", "BNR34CuEM", "BNR34CuKO", "BNR34CuMINIGT", "BNR34CuZE",
  "BPFJ3RCuGS", "CZ4ACuCM", "CZ4ACuSB", "CZ4ACuSE", "CZ4ACuXN", "DB06CuIN",
  "DB06CuTS", "DK4ACuWF", "EA21RCuDR", "FD3SCuDF", "FD3SCuSN", "FD3SCuTG",
  "FD3SCuWC", "FL5CuMINIGT", "GB121", "GB121CuMINIGT", "GCZ32CuKH", "GCZ32CuSA",
  "GDBFCuLC", "GRS184CuSR", "GXPA16CuSA", "JZA70CuFM", "JZA70CuTU", "JZA80CuDeFT",
  "JZA80CuMINIGT", "JZA80CuNA", "JZA80CuSH", "JZA80CuSN", "JZA80CuST", "JZA80DeBO",
  "JZX100CuIT", "LA400KCuGL", "LA400KCuTD", "LFA10CuCD", "NA2CuDeLB", "NA2CuLD",
  "NA2DeRK", "NC1CuRE", "NC1MCuFM", "NC1MCuFW", "OtTAXI", "R35MCuEX",
  "R35MCuSI", "RZ34CuMD", "S30CuUN", "SE3PCuMA", "SE3PCuMC", "VABCuCD",
  "VABCuDeCD", "VABCuYT", "VABDeDA", "VBHCuPL", "VBHCuTL", "VMGCuKD",
  "VMGCuKH", "VMGCuKO", "Z16ACuDS", "Z16ACuON", "Z16ACuSK", "Z33CuKD",
  "Z34CuMR", "ZC6CuJA", "ZD8CuDW", "ZD8CuTR", "ZN6CuBH", "ZN6CuRG",
  "ZN6CuRG2", "ZN8CuRS", "ZN8CuRZ"
)
```

What the options do:

| Option | Meaning |
|---|---|
| `-a $key` | The AES key |
| `to-legacy` | Converts the packed assets to the classic `.uasset` / `.uexp` / `.ubulk` files |
| `--version UE5_6` | The engine version used with this game |
| `--no-shaders --no-script-objects` | Skips parts that are not needed for textures |
| `-f <text>` | Only files whose path contains that text. It can be repeated. The slashes around the code matter: without them, `BCNR33CuSI` would also match `BCNR33CuSI2`. |
| `$paks` | Give the whole `Paks` folder, not one file, because assets refer to each other across archives |
| `extracted` | Output folder |

Each texture becomes up to three files that must stay together:

- `.uasset`: names and references
- `.uexp`: size, pixel format and, for small textures, the pixels
- `.ubulk`: the pixels of the large sizes, largest first (the smallest textures do not have this file)

## 4. Convert to PNG

Save this as `tex2png.py` in the working folder:

```python
"""Convert Unreal textures (.uasset + .uexp + .ubulk, as written by "retoc to-legacy") to PNG.
Usage:  python tex2png.py <folder with extracted files> <output folder>
Needs:  pip install pillow
"""
import io, os, re, struct, sys
from PIL import Image

# Unreal pixel format -> (DXGI format, bytes per pixel)
FORMATS = {b"PF_DXT1": (71, .5), b"PF_DXT3": (74, 1), b"PF_DXT5": (77, 1), b"PF_BC4": (80, .5),
           b"PF_BC5": (83, 1), b"PF_BC7": (98, 1), b"PF_B8G8R8A8": (87, 4)}


def decode(uexp):
    data = open(uexp, "rb").read()
    found = re.search(rb"PF_\w+", data)
    if not found:
        return None                                   # not a texture
    name, at = found.group(), found.start()
    width, height = struct.unpack_from("<ii", data, at - 16)
    if name not in FORMATS:
        raise ValueError("pixel format " + name.decode())
    dxgi, size = FORMATS[name]
    need = int(((width + 3) // 4 * 4) * ((height + 3) // 4 * 4) * size) if size != 4 else width * height * 4
    bulk = uexp[:-5] + ".ubulk"
    if os.path.exists(bulk):                          # the largest mip comes first
        pixels = open(bulk, "rb").read(need)
    else:                                             # small textures live inside the .uexp
        start = found.end() + 13
        pixels = data[start:start + need]
    if len(pixels) < need:
        raise ValueError(f"only {len(pixels)} of {need} bytes")
    if name == b"PF_B8G8R8A8":
        return Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
    dds = (b"DDS " + struct.pack("<7I", 124, 0x81007, height, width, need, 0, 0) + b"\0" * 44
           + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
           + struct.pack("<5I", dxgi, 3, 0, 1, 0))
    image = Image.open(io.BytesIO(dds + pixels))
    image.load()
    return image


source, target = sys.argv[1:3]
done = failed = 0
for folder, _, files in os.walk(source):
    for file in sorted(files):
        if not file.lower().endswith(".uexp"):
            continue
        path = os.path.join(folder, file)
        car = os.path.basename(os.path.dirname(folder))     # .../<car>/Textures/<file>
        try:
            image = decode(path)
            if image is None:
                continue
            os.makedirs(os.path.join(target, car), exist_ok=True)
            image.save(os.path.join(target, car, file[:-5] + ".png"))
            done += 1
        except Exception as error:
            failed += 1
            print("FAILED", car, file, error)
print(done, "textures converted,", failed, "failed")
```

Then run:

```powershell
pip install pillow
python tex2png.py extracted png
```

You get one folder per car inside `png`. Converting all the cars takes a few minutes. The script only reads the largest version of each texture (mip 0).

**Alternative with a window:** [FModel](https://fmodel.app/) can browse the archives and save textures as PNG. It needs the same AES key and the engine set to UE 5.6, and it may ask for a mappings file (`.usmap`) for this game. This route was not tested for this guide.

## 5. What each texture is

| Name ending | Content |
|---|---|
| `_CusVinyl` | **The livery.** Color in RGB; alpha says where the design covers the paint. |
| `_CusVinyl_MRS`, `_Metal` | Surface properties of the livery (metal and roughness, going by the name; the exact channels were not checked) |
| `_Pearl`, `_Glitter`, `_GlitterMask`, `_BodyEF`, `_effect` | Special paint effects on some cars |
| `_BodyParts_Base` | Color of grilles, lights, trim and other parts |
| `_BodyParts_Nomal` / `_Normal` | Normal map (the game's own files often misspell it) |
| `_BodyParts_MRS`, `_Mask`, `_EmiMask` | Surface properties and masks, such as the parts that light up |
| `_BrakeParts_Base` | Brakes |
| `_UnderShadow_Base` | Shadow under the car |
| `_Wheel_00_Base`, `_Wheel_00_Metal` | Wheels |

### The transparent parts of a livery

Where the alpha of `_CusVinyl` is 0, the car shows its base paint, so an image viewer may show odd colors or nothing there. The base color is not in the texture. It is the `BaseColor` parameter of the car's paint material, and section 6 lists it already converted to a normal hex color. To see the livery as it looks on the car:

```
result = base color x (1 - alpha) + livery x alpha
```

In Photoshop, GIMP or similar, that is the livery on top of a layer filled with the base color. The game also adds metal, pearl and reflections, so the color on screen will differ a little.

### Putting it on a model

The livery uses the first UV channel (channel 0) of the body mesh and applies only to the painted parts. The meshes are in the same car folder, outside `Textures`.

### File names that do not follow the pattern

- Some end in `_CusViny`, without the final "l".
- `BPFJ3RCuGS` uses `T_BRFJ3RCuGS_CusVinyl`; `ZD8CuDW` uses `T_ND8CuDW_CusViny`; `FD3SCuDF` uses `FD3S_CusVinyl`.
- `GRS184CuSR` and `OtTAXI` end in `_Vinyl`.

Go by the table below, which comes from the texture each car's paint material points to, not from file names.

## 6. Cars, liveries and base colors

"Opponent" is the name in the English version of the game. A dash means no opponent in our table drives that exact car: many of those are special cars, or other versions of the same one. "None" means the paint material has no livery texture. "Not set" means the material does not define its own base color.

| Code | Car name | Opponent | Livery texture | Extra livery textures | Base color |
|---|---|---|---|---|---|
| `AE86LCuGA` | ROLLING GAL NO. 1 | ROLLING GAL NO. 1 | `T_AE86LCuGA_CusVinyl` | - | `#000000` |
| `AE86LCuRM` | ROLLING MASTER | ROLLING MASTER | `T_AE86LCuRM_CusVinyl` | - | `#ff4639` |
| `AE86TCuRG` | ROLLING GUY NO. 1 | ROLLING GUY NO. 1 | `T_AE86TCuRG_CusViny` | - | `#3f3f3f` |
| `AP1CuRW` | RUMORED WRITER | RUMORED WRITER | `T_AP1CuRW_CusVinyl` | `T_AP1CuRW_CusVinyl_MRS` | `#f7e6f3` |
| `BCNR33CuSI` | POLARIS | - | `T_BCNR33CuSI_CusVinyl` | - | `#4b5865` |
| `BCNR33CuSI2` | POLARIS | ETERNAL POLARIS | `T_BCNR33CuSI2_CusVinyl` | - | `#4b5865` |
| `BK3PCuPG` | PLAYFUL GENTLEMAN | PLAYFUL GENTLEMAN | `T_BK3PCuPG_CusVinyl` | - | `#000000` |
| `BNR32CuCM` | HASEGAWA GAL MAI | CHARACTER MODEL MAI | `BNR32CuCM_CusVinyl` | - | `#4b5865` |
| `BNR34CuEM` | UNRIVALED EMPEROR | UNRIVALED EMPEROR | `T_BNR34CuEM_CusVinyl` | `T_BNR34CuEM_CusVinyl_MRS` | `#0d00ff` |
| `BNR34CuKO` | IRON R | - | `T_BNR34CuKO_CusVinyl` | - | `#31312f` |
| `BNR34CuMINIGT` | GT-R MINI GT CUSTOM | - | `T_BNR34CuMINIGT_CusVinyl` | - | `#000000` |
| `BNR34CuZE` | RECORD:0 | RECORD:0 | `T_BNR34CuZE_CusVinyl` | `T_BNR34CuZE_CusVinyl_MRS` | `#2348de` |
| `BPFJ3RCuGS` | SHUWA SHUWA | SHUWA SHUWA STRONG | `T_BRFJ3RCuGS_CusVinyl` | `T_BRFJ3RCuGS_CusVinyl_Metal` | not set |
| `CZ4ACuCM` | CRAZY MONKEY | CRAZY MONKEY | `T_CZ4ACuCM_CusVinyl` | - | `#deff00` |
| `CZ4ACuSB` | SKULL BULLET | SKULL BULLET | `T_CZ4ACuSB_CusVinyl` | - | not set |
| `CZ4ACuSE` | SANDSTORM EMPEROR | SANDSTORM EMPEROR | `T_CZ4ACuSE_CusVinyl` | `T_CZ4ACuSE_CusVinyl_MRS` | `#ffff00` |
| `CZ4ACuXN` | RECORD:X | RECORD:X | `T_CZ4ACuXN_CusVinyl` | `T_CZ4ACuXN_CusVinyl_MRS` | `#e30000` |
| `DB06CuIN` | THE BASTARD | SNAKE EYES | `T_DB06CuIN_Cusvinyl` | `T_DB06CuIN_Cusvinyl_MRS` | `#ff0000` |
| `DB06CuTS` | MR.KAWAGOE | KAWAGOE HANDSOME | `T_DB06CuTS_CusVinyl` | - | `#fffcf2` |
| `DK4ACuWF` | WHITE FAIRY | THE ENCHANTING WHITE FAIRY | `T_DK4ACuWF_CusVinyl` | - | `#ffe9f6` |
| `EA21RCuDR` | DEVIL ROAD RUN! | DEVIL ROAD RUN | `T_EA21RCuDR_CusVinyl` | - | `#6520e3` |
| `FD3SCuDF` | DIRTY FOX | DIRTY FOX | `FD3S_CusVinyl` | - | `#05c6e5` |
| `FD3SCuSN` | SILVER NOBLEMAN | SILVER NOBLEMAN | `T_FD3SCuSN_CusViny` | `T_FD3SCuSN_CusViny_MRS` | `#f3f3f3` |
| `FD3SCuTG` | TAILGUNNER | PURSUING TAILGUNNER | none | - | `#c20000` |
| `FD3SCuWC` | WHITE CHARISMA | WHITE CHARISMA | `T_FD3SCuWC_CusViny` | - | `#d5d6da` |
| `FL5CuMINIGT` | CIVIC MINI GT CUSTOM | - | `T_FL5CuMINIGT_CusVinyl` | - | `#000000` |
| `GB121` | Datsun Sunny Truck 1200 Long Body Deluxe (GB121) '79 | - | none | - | not set |
| `GB121CuMINIGT` | Sunny Truck MINI GT CUSTOM | - | `T_GB121CuMINIGT_CusVinyl` | `T_GB121CuMINIGT_CusVinyl_MRS` | `#f25200` |
| `GCZ32CuKH` | GOLDEN Z | - | `T_GCZ32CuKH_CusVinyl` | - | `#cdb600` |
| `GCZ32CuSA` | HASEGAWA GAL AI | SCALE MODEL AI | `T_GCZ32CuSA_CusVinyl` | `T_GCZ32CuSA_CusVinyl_MRS` | `#c4a7ff` |
| `GDBFCuLC` | LIGHTSPEED COURIER | LIGHTSPEED COURIER | `T_GDBFCuLC_CusVinyl` | - | not set |
| `GRS184CuSR` | SPORTS SLAYER | SPORTS SLAYER | `T_GRS184CuSR_Vinyl` | - | `#efc000` |
| `GXPA16CuSA` | MS.YOKOHAMA | YOKOHAMA CUTIE | `T_GXPA16CuSA_CusVinyl` | `T_GXPA16CuSA_CusVinyl_MRS` | not set |
| `JZA70CuFM` | HASEGAWA GAL MII | FIGURE MII | `T_JZA70CuFM_CusVinyl` | - | `#312926` |
| `JZA70CuTU` | WEEKLY TUESDAY | TUESDAY'S BIG TEACHER | `T_JZA70CuTU_CusVinyl` | - | not set |
| `JZA80CuDeFT` | FLOWER TARO | FLOWER SELLER TARO | `T_JZA80CuDeFT_CusVinyl` | - | `#f9f9f9` |
| `JZA80CuMINIGT` | SUPRA MINI GT CUSTOM | - | `T_JZA80CuMINIGT_CusVinyl` | - | `#000000` |
| `JZA80CuNA` | NAMAHAGE | NAMAHAGE | `T_JZA80CuNA_CusVinyl` | `T_JZA80CuNA_CusVinyl_MRS` | not set |
| `JZA80CuSH` | SHADOW EYES | SHADOW EYES | `T_JZA80CuSH_CusVinyl` | `T_JZA80CuSH_CusVinyl_MRS` | not set |
| `JZA80CuSN` | REVENGE EYES | REVENGE EYES | `T_JZA80CuSN_CusVinyl` | `T_JZA80CuSN_CusVinyl_MRS` | not set |
| `JZA80CuST` | STEEL HEART | STEEL HEART | `T_JZA80CuST_CusVinyl` | `T_JZA80CuST_CusVinyl_MRS` | `#ff99ff` |
| `JZA80DeBO` | BOMEX Racing GT CONCEPT V001 | - | `T_JZA80DeBO_CusVinyl` | - | `#f9f9f9` |
| `JZX100CuIT` | ITTETSU | STUBBORN STRAIGHT | `T_JZX100CuIT_CusVinyl_1`, `T_JZX100CuIT_CusVinyl_2` | `T_JZX100CuIT_CusVinyl_MRS1`, `T_JZX100CuIT_CusVinyl_MRS2` | `#ededed` |
| `LA400KCuGL` | GOLD LICENSE | GOLD LICENSE | `T_LA400KCuGL_CusVinyl` | `T_LA400KCuGL_CusVinyl_Metal` | `#86711b` |
| `LA400KCuTD` | TRANCE DRIVE | TRANCE DRIVE | `T_LA400KCuTD_CusVinyl` | - | `#457cff` |
| `LFA10CuCD` | CYBER LFA | CYBER DAME | none | - | not set |
| `NA2CuDeLB` | LOYAL BUTLER | LOYAL BUTLER | `T_NA2CuDeLB_CusVinyl` | `T_NA2CuDeLB_CusVinyl_MRS` | not set |
| `NA2CuLD` | NIGHTMARE | DREAMING SPIRIT | `T_NA2CuLD_CusVinyl` | - | `#c8b27a` |
| `NA2DeRK` | RouteKS BODY KIT NA2 | - | `T_NA2DeRK_CusVinyl` | `T_NA2DeRK_CusVinyl_MRS` | not set |
| `NC1CuRE` | THE LEGEND | SWIFT EMPEROR | `T_NC1CuRE_CusVinyl` | `T_NC1CuRE_CusVinyl_MRS` | not set |
| `NC1MCuFM` | PRINCE | FOREIGN PRINCE | `T_NC1MCuFM_CusViny` | - | `#fdfdff` |
| `NC1MCuFW` | PRINCESS | FOREIGN PRINCESS | `T_NC1MCuFW_CusViny` | - | `#eeeef0` |
| `OtTAXI` | CROWN ATHLETE G Package (GRS184) '05 | - | `T_OtTAXI_Vinyl` | - | `#dfdbd3` |
| `R35MCuEX` | REX EX MACHINA | MACHINE LIGHT KING | `T_R35MCuEX_CusVinyl` | `T_R35MCuEX_CusVinyl_MRS` | `#bcbcbc` |
| `R35MCuSI` | ETERNAL POLARIS | - | `T_R35MCuSI_CusVinyl` | `T_R35MCuSI_CusVinyl_MRS`, `T_R35MCuSI_CusVinyl_Glitter`, `T_R35MCuSI_CusVinyl_Pearl` | `#303c4a` |
| `RZ34CuMD` | MONEY DREAM | MONEY DREAM | `T_RZ34CuMD_CusVinyl` | `T_RZ34CuMD_CusVinyl_MRS` | `#ff6400` |
| `S30CuUN` | UNKNOWN | ??? | none | - | `#005995` |
| `SE3PCuMA` | GLOOMY ANGEL | MELANCHOLIC ANGEL | `T_SE3PCuMA_CusViny` | - | `#ffffff` |
| `SE3PCuMC` | MIDNIGHT CINDERELLA | CINDERELLA PAST MIDNIGHT | `T_SE3PCuMC_CusViny` | - | not set |
| `VABCuCD` | CRIMSON DEVIL | CRIMSON DEVIL | `T_VABCuCD_CusVinyl` | `T_VABCuCD_CusVinyl_MRS` | `#ffe189` |
| `VABCuDeCD` | CHIC DASH | CHIC SPRINT | `T_VABCuDeCD_CusVinyl` | - | `#4f4e4c` |
| `VABCuYT` | YAMI TENGU | DARK TENGU | `T_VABCuYT_CusVinyl` | - | `#000000` |
| `VABDeDA` | WRX STI ELECTRICO | - | none | - | `#9d9c99` |
| `VBHCuPL` | WAILING PLUTO | WAILING PLUTO | `T_VBHCuPL_CusVinyl` | - | `#00ffc0` |
| `VBHCuTL` | TORNADO OF LOVE | TORNADO OF LOVE | `T_VBHCuTL_CusVinyl` | - | `#ffd1d3` |
| `VMGCuKD` | KURENAI DOZ | CRIMSON BOY | `T_VMGCuKD_CusVinyl` | `T_VMGCuKD_CusVinyl_Metal` | `#e90000` |
| `VMGCuKH` | KONJIKI HANNYA | GOLDEN HANNYA | `T_VMGCuKH_CusVinyl` | - | `#cdb600` |
| `VMGCuKO` | KUROGANE OKINA | IRON OLD MAN | `T_VMGCuKO_CusVinyl` | - | `#31312f` |
| `Z16ACuDS` | DYING STAR | DYING STAR | `T_Z16ACuDS_CusVinyl` | `T_Z16ACuDS_CusVinyl_MRS` | `#264cb0` |
| `Z16ACuON` | RECORD:01 | RECORD:01 | `T_Z16ACuON_CusVinyl` | - | `#504e4d` |
| `Z16ACuSK` | SPIRIT KIRIKO | SPIRIT KIRIKO | `T_Z16ACuSK_CusVinyl` | `T_Z16ACuSK_CusVinyl_MRS`, `T_Z16ACuSK_CusVinyl_GlitterMask` | not set |
| `Z33CuKD` | CRIMSON Z | - | `T_Z33CuKD_CusVinyl` | `T_Z33CuKD_CusVinyl_Metal` | `#ff0000` |
| `Z34CuMR` | MIDNIGHT ROSE | MIDNIGHT ROSE | `T_Z34CuMR_CusVinyl` | `T_Z34CuMR_CusViny_MRS` | `#c4a7ff` |
| `ZC6CuJA` | JACKKNIFE | TREACHEROUS JACKKNIFE | `T_ZC6CuJA_CusVinyl` | - | `#deaa5c` |
| `ZD8CuDW` | CHIRITSUMO | EVERY-LITTLE-BIT WARRIOR | `T_ND8CuDW_CusViny` | - | `#000000` |
| `ZD8CuTR` | THUNDER ROAD | THUNDER ROAD | `T_ZD8CuTR_CusViny` | `T_ZD8CuTR_CusViny_MRS` | `#e4e6f3` |
| `ZN6CuBH` | BLOODHOUND | BLOODHOUND | `T_ZN6CuBH_CusViny` | - | `#5f3d79` |
| `ZN6CuRG` | ROULETTE GUY NO. 1 | ROULETTE GUY NO. 1 | `T_ZN6CuRG_CusVinyl` | - | `#007332` |
| `ZN6CuRG2` | ROULETTE GUY NO. 2 | ROULETTE GUY NO. 2 | `T_ZN6CuRG2_CusVinyl` | - | `#007332` |
| `ZN8CuRS` | RISING SEAMAN | RISING SEAMAN | `T_ZN8CuRS_CusViny` | - | `#acb5bc` |
| `ZN8CuRZ` | RETURN OF ZORO | RETURN OF ZORRO | `T_ZN8CuRZ_CusViny` | - | `#ffd300` |

## 7. Putting edited textures back (mods)

The game does not read PNG files. An edited PNG has to go back into the original texture files, and those are packed into a small extra archive. The game's own archives are not changed.

What was checked, with the car `VMGCuKH` (GOLDEN HANNYA):

- All 669 textures went from PNG back to texture files with no edit and came out identical, byte for byte.
- An archive made from the original, unedited livery holds exactly the same data and identifiers as the game's own archive.
- An edited livery was packed, extracted again and matched the edited files.
- **The edited livery was loaded in the running game** (Steam version, December 2026) from the `Paks\~mods` folder. It showed on the car in the garage, with the rest of the livery unchanged.

Only this one livery was tried in the game. Using a livery on another car, and editing other kinds of texture, were not tried there.

### Step 1: edit the PNG

Use the PNG from step 4 of this guide. Keep the size and keep the alpha channel: in a livery, alpha 255 shows your design and alpha 0 shows the base paint. In GIMP and Photoshop, check that the export keeps the transparency.

### Step 2: back to a texture

You need the original `.uasset`, `.uexp` and `.ubulk` files from section 3, still inside their `TokyoXtremeRacer/...` folders. Save this as `png2tex.py` in the working folder:

```python
"""Put an edited PNG back into an Unreal texture (.uasset + .uexp + .ubulk, as written by "retoc to-legacy").
Usage:  python png2tex.py <original .uexp> <edited .png> <mod folder>
        python png2tex.py <original .uexp> <edited .png> <mod folder> --as <other car's original .uexp>
The mod folder gets the same "TokyoXtremeRacer/..." path as the original file. The original files are not changed.
With --as, the picture replaces the texture of the other car (the PNG is resized if needed).
Needs:  pip install "pillow>=11.2"
"""
import io, os, re, shutil, struct, sys
from PIL import Image, ImageChops

# Unreal pixel format -> (DXGI format, bytes per 4x4 block, name Pillow writes)
FORMATS = {"PF_DXT1": (71, 8, "DXT1"), "PF_DXT5": (77, 16, "DXT5"), "PF_BC5": (83, 16, "BC5"),
           "PF_BC7": (98, 16, None), "PF_B8G8R8A8": (87, 64, None)}


def read(uexp):
    """Format, size and the place of every mip: (file, offset, length, width, height)."""
    data = open(uexp, "rb").read()
    found = re.search(rb"PF_\w+", data)
    if not found:
        sys.exit("not a texture: " + uexp)
    name = found.group().decode()
    if name not in FORMATS:
        sys.exit("pixel format not supported: " + name)
    width, height = struct.unpack_from("<ii", data, found.start() - 16)
    bulk = uexp[:-5] + ".ubulk"
    bulk = open(bulk, "rb").read() if os.path.exists(bulk) else b""
    at, count = found.end() + 9, struct.unpack_from("<i", data, found.end() + 5)[0]
    mips, used = [], 0
    for i in range(count):
        w, h = max(1, width >> i), max(1, height >> i)
        size = w * h * 4 if name == "PF_B8G8R8A8" else ((w + 3) // 4) * ((h + 3) // 4) * FORMATS[name][1]
        at += 4                                       # index of the data
        if used + size <= len(bulk):
            mips.append(("bulk", used, size, w, h))
            used += size
        else:
            mips.append(("uexp", at, size, w, h))
            at += size
        if struct.unpack_from("<ii", data, at) != (w, h):
            sys.exit(f"unexpected layout at mip {i}")
        at += 12
    if used != len(bulk):
        sys.exit("the .ubulk file does not match the .uexp file")
    return name, width, height, mips, data, bulk


def decode(name, w, h, raw):
    if name == "PF_B8G8R8A8":
        return Image.frombytes("RGBA", (w, h), raw, "raw", "BGRA")
    head = (b"DDS " + struct.pack("<7I", 124, 0x81007, h, w, len(raw), 0, 0) + b"\0" * 44
            + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
            + struct.pack("<5I", FORMATS[name][0], 3, 0, 1, 0))
    image = Image.open(io.BytesIO(head + raw))
    image.load()
    return image


def encode(name, image):
    if name == "PF_B8G8R8A8":
        return image.convert("RGBA").tobytes("raw", "BGRA")
    if not FORMATS[name][2]:
        sys.exit(name + " cannot be written by this script: use the Unreal Editor for this texture")
    w, h = image.size
    if w % 4 or h % 4:                                # the smallest mips still use whole 4x4 blocks
        full = Image.new(image.mode, ((w + 3) // 4 * 4, (h + 3) // 4 * 4))
        for x in range(0, full.width, w):
            for y in range(0, full.height, h):
                full.paste(image, (x, y))
        image = full
    out = io.BytesIO()
    image.save(out, "DDS", pixel_format=FORMATS[name][2])
    size = ((image.width + 3) // 4) * ((image.height + 3) // 4) * FORMATS[name][1]
    return out.getvalue()[-size:]


def shrink(image, size):
    return image if image.size == size else image.resize(size, Image.Resampling.BOX)


def merge(name, new, old, before, after):
    """Blocks that were not edited keep the original bytes, so they lose no quality."""
    if name == "PF_B8G8R8A8" or before.size != after.size or min(after.size) < 4:
        return new if before.tobytes() != after.tobytes() else old
    parts = ImageChops.difference(before, after).split()
    diff = parts[0]
    for part in parts[1:]:
        diff = ImageChops.lighter(diff, part)
    changed = diff.point([0] + [255] * 255).reduce(4).tobytes()
    step, out = FORMATS[name][1], bytearray(old)
    for i, edited in enumerate(changed):
        if edited:
            out[i * step:(i + 1) * step] = new[i * step:(i + 1) * step]
    return bytes(out)


args = sys.argv[1:]
target = None
if "--as" in args:
    i = args.index("--as")
    target = args[i + 1]
    del args[i:i + 2]
if len(args) != 3:
    sys.exit(__doc__)
source, png, folder = args
target = target or source
name, width, height, mips, uexp, bulk = read(target)
files = {"uexp": bytearray(uexp), "bulk": bytearray(bulk)}
first = mips[0]
before = decode(name, width, height, bytes(files[first[0]][first[1]:first[1] + first[2]]))
after = Image.open(png).convert(before.mode)
if after.size != (width, height):
    print(f"resizing {after.size} to {(width, height)}")
    after = after.resize((width, height), Image.Resampling.LANCZOS)
for where, at, size, w, h in mips:
    a, b = shrink(before, (w, h)), shrink(after, (w, h))
    if a.tobytes() == b.tobytes():
        continue
    old = bytes(files[where][at:at + size])
    new = merge(name, encode(name, b), old, a, b)
    if len(new) != size:
        sys.exit("wrong size after compressing")
    files[where][at:at + size] = new
path = os.path.abspath(target).replace("\\", "/")
inside = re.search("/(TokyoXtremeRacer/(Content|Plugins)/.*)", path)
if not inside:
    sys.exit("keep the original file inside its TokyoXtremeRacer/... folders")
out = os.path.join(folder, inside.group(1)).replace("\\", "/")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(target[:-5] + ".uasset", out[:-5] + ".uasset")
open(out, "wb").write(files["uexp"])
if bulk:
    open(out[:-5] + ".ubulk", "wb").write(files["bulk"])
print("written:", out, name, f"{width}x{height}", len(mips), "mips")
```

Then, for example:

```powershell
pip install "pillow>=11.2"
$tex = "TokyoXtremeRacer/Content/ITSB/ArtAssets/Models/Car/Body/Custom/VMGCuKH/Textures/T_VMGCuKH_CusVinyl"
python png2tex.py "extracted/$tex.uexp" "edited.png" mod
```

Run it once for each texture you changed, always with the same `mod` folder. The script rebuilds all the smaller sizes too. Parts of the picture you did not touch keep the original data; edited parts are compressed again, with a small loss.

It writes DXT1, DXT5, BC5 and uncompressed textures. It cannot write edited **BC7** textures (25 of the 669): for those, use the Unreal Editor.

### Step 3: pack

```powershell
mkdir pak
.\retoc.exe to-zen --version UE5_6 mod "pak\zz_MyLivery_P.utoc"
```

This makes three files that must stay together: `.utoc`, `.ucas` and `.pak`. Keep the `_P` at the end of the name: Unreal gives such archives priority over the normal ones. The AES key is not needed for this step.

### Step 4: install and remove

1. Close the game.
2. Create a folder called `~mods` inside the game's `Paks` folder and copy the three files there.
3. Start the game and look at the car.

To remove the mod, close the game and delete the three files. If the game does not start or the car looks wrong, do the same. After a game update, extract the original again and rebuild the mod.

The mod changes the texture for every car that uses it, including the opponent's.

### Using a livery on another car

```powershell
python png2tex.py "<livery car>.uexp" "livery.png" mod --as "<target car>.uexp"
```

This writes the picture into the livery texture of the target car. What to expect:

- Every livery is drawn for the UV layout of one body. On the same model with the same body it has a good chance of fitting. On a different model the design will be in the wrong places, and you have to move the pieces by hand.
- A practical way is to open the target car's own livery as a guide layer, and cut logos and shapes from the other PNG onto it.
- The target car needs a livery texture of its own. Cars marked "none" in section 6, and most normal cars, have none in their paint material, so replacing a texture is not enough for them.
- The base paint does not come along: it is a parameter of the material (section 6).
- `_MRS`, `_Metal` and other companion textures of the target car still follow its old design. Edit or replace them as well, or the shine will show the old shapes.
- Do not convert a normal map or a mask as if it were a livery. Replace each kind of texture with the same kind.

## 8. Problems

| What happens | What to do |
|---|---|
| Error about encryption or AES | The key is wrong or incomplete. Check that `aes.txt` has only the key, starting with `0x`. A game update may have changed it. |
| Error about Oodle | Put `oo2core_9_win64.dll` next to `retoc.exe`. |
| 0 files extracted | Check the car code and the slashes in the filter, and that `$paks` points to the `Paks` folder. |
| `only X of Y bytes` in the converter | The `.ubulk` file is missing or incomplete. Extract that car again. |
| `pixel format ...` in the converter | A format the script does not know. No opponent car needed another one in our test. |
| Normal maps look red and green | That is expected: they store two channels, and the third is calculated from them. |
| `cannot be written by this script` | An edited BC7 texture. Use the Unreal Editor for it. |
| `unexpected layout` or `does not match` in `png2tex.py` | The three original files are not from the same extraction. Extract that car again. |
| The mod does nothing in the game | Check that the three files are in `Paks\~mods`, have the same name and end in `_P`, and that the path inside `mod` starts with `TokyoXtremeRacer`. |

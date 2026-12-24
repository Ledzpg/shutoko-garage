# Tokyo Xtreme Racer - Save Editor

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-main_banner.png">

Yet, another Save Game editor for Tokyo Xtreme Racer.

Another Educational tool that I made for acquiring player data. At the moment, the current scope is limited to player data and owned vehicle data.

## Dependencies
+ ### Python 3.10
+ ### [TomSchimansky/CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)  
+ ### [trumank/uesave-rs [CLI Tool]](https://github.com/trumank/uesave-rs)

## Installation

### Python
You can run this project simply by clone this project, install dependencies, for ```uesave.exe``` need to be installed in ```{project_dir}/bin```, and make new dir ```{project_dir}/bin/temp```, and run the app ```gui.py```

### Binary
You can download packaged version of the program in [Releases](https://github.com/rafliard23/txr-use-py/releases/). To run the app, extract the files and start the ```txr_use.exe```


## Fork notes

**Tested with Tokyo Xtreme Racer game versions 1.5 and 1.6.**

This fork makes the editor work with the save format written by current Tokyo Xtreme Racer builds:

- **Save container**: current saves are wrapped as `CMTA` + bare `GVAS` payload + a trailing little-endian CRC32 (computed over everything between the magic and the CRC). `utils/io.py` now strips the wrapper before `uesave to-json` and rebuilds it (with a fresh CRC32) after `from-json`. Older unwrapped saves still load and are written back unwrapped.
- **Python 3.11+ crash**: `set_player_data` used `str.__sizeof__()` comparisons as an "is empty" test, which only held on Python 3.10 and raised `ValueError` on newer versions. It now checks for empty strings directly.
- **Use uesave 0.6.2**: the app expects the JSON layout emitted by `uesave` 0.6.x. The 0.7.x releases use a different schema-based layout and are **not** compatible. Download `uesave_cli-x86_64-pc-windows-msvc.zip` from [trumank/uesave v0.6.2](https://github.com/trumank/uesave/releases/tag/v0.6.2) and put `uesave.exe` in `bin/` (this folder is git-ignored).

- **Car picker**: the *Add Car* button opens a searchable list of all 150 known chassis codes, filterable by Original / Custom. Cars can be added to the garage or just unlocked in the dealership (`CanBoughtCarNameIds_0`). Each entry shows its kind, the owner code, and the rival IDs (`Rival_xxxx` / `Boss_xxxx` / `Wan_xxxx`) whose rows in the game's rival table reference that code (`utils/car_rivals.json`). The game data has no readable driver names, so you can optionally map codes to names in `utils/car_drivers.json`. `LISTA-DE-CARROS.txt` has the full list.
- **Vehicle Setup tab**: select a car in *Vehicles List*, then edit its gear ratios, alignment, suspension, LSD, brake/ABS/TCS settings, tires, brake discs, paint (factory index or custom color) and license plate. It also shows an estimated **Speed Metric**, per-gear top speeds, a gear-ratio optimizer and per-car **C1 / Wangan tune profiles** that you can switch with one click (see below). Values are validated before anything is written (a bad value cancels Apply/Save); the logic lives in `utils/car_setup.py`. The game's own limits for each value are not checked.
- **`Abrir TXR USE.bat`** (Windows): launches the editor with a Python that has `customtkinter` installed.

## Vehicle Setup tab (fork) - feature list

Open a car from the **Vehicle** selector at the top of the tab (or pick it in *Vehicles List*; the `<` / `>` buttons step through the garage). Nothing is written to the save until you press **Apply Changes** and then **Save**.

### Editable settings
- **Gear ratios** (each gear + final gear + reverse): slider, `-` / `+` buttons (hold to repeat; the longer you hold, the faster it steps) and a number box, all kept in sync. Step is 0.001, like the game.
- **Alignment, suspension, LSD, brakes / ABS / TCS, tires, brake discs**, paint (factory index or custom color) and license plate.
- **LSD type** selector (1 way / 1.5 way / 2 way) next to the LSD values.
- Values are validated before anything is written; a bad value cancels Apply/Save.

### Gear-ratio sliders: recommended range
- The light-green band on each slider is the game's own recommended range: the car's stock ratio +/- 1.0, clamped to the game's slider limits (gears 0.5 - 9.999, final gear 2.0 - 6.0).
- The handle turns **orange** when a ratio is outside that band. The numbers can still be typed outside it, but the panel shows a warning.
- Next to every gear row the **top speed in that gear** (km/h) is shown, like the game's tune screen; the fastest gear is highlighted. A warning appears when a gear is higher than the previous one.

### Estimated performance (Speed Metric)
The panel under the gearing shows what the game's tune screen shows, recalculated live while you move the sliders or change the installed parts:
- **Speed Metric**, **top speed**, **weight** and **0-150 km/h** time. Next to the Speed Metric a green **▲** / red **▼** marker shows how much it went up or down compared with the gear ratios currently saved in the car (like the game's tune screen); it resets after Apply Changes.
- **Rolling start 59-150 km/h** time, with and without the installed nitro, and how long that nitro lasts.
- **Traction limit** info: warns when the launch (or full-boost run) is limited by tire grip, and shows the estimated minimum 1st-gear speed for the car's drivetrain, tire compounds and TCS setting.
- **Limit** line (when a maximum Speed Metric is set): how far you are over or under it.

How it works: the editor ports the game's own vehicle simulation (engine torque curve from the car data, drivetrain, aerodynamic drag, rolling resistance, shift points at redline minus 200 rpm, tuned weight plus a 100 kg driver) to Python. Speed Metric is `top speed + 1000 / (0-150 km/h time)`. The part effects come from the game's tune-part tables (`utils/tune_parts.json`) and the per-car physics data (`utils/car_physics.json`, 164 cars), both extracted from the game files.
It is an **estimate**: it was calibrated against in-game screenshots (e.g. Z33: 5 of 5 values exact, BNR34 within about 0.4), but may be off by a small amount, especially for cars with unusual setups.

### Find best gear ratios (optimizer)
The **Find best gear ratios** button searches for the best gearing for the *currently installed parts*. Press it again to cancel; the result is only written to the sliders, nothing is saved until you Apply + Save.

| Option | What it does |
|---|---|
| **Stay in recommended range** | Keeps every ratio inside the green band (what the game's sliders recommend). Turn off to search the full slider range. |
| **Balanced (even steps, good launch)** | Optimizes top speed **plus** a rolling-start acceleration bonus (with nitro, if installed, and tire-grip limiting) instead of the raw Speed Metric. It also requires: no gear step larger than about 1.5; steps that do not grow toward the higher gears; no "wasted" gear (each gear must reach at least 3% more speed than the previous one); and, after every upshift, the engine must land where it still makes most of its peak power and torque. Turn it off to maximize the pure Speed Metric (this usually gives a very short 1st gear, around 50 km/h, which tends to spin the wheels). In balanced mode the result can have a lower Speed Metric than the current gears: it is accepted only when the launch gets at least 0.05 s faster, and both values are shown. |
| **Auto 1st gear from tire grip** | Enabled by default in balanced mode: sets the minimum 1st-gear top speed automatically from the car's tire grip, weight transfer, drivetrain split (FWD/RWD/AWD), tire compounds, TCS setting and nitro. It never goes above 115 km/h (a limit taken from simulations, not from the game): on light AWD cars with a lot of torque the grip limit alone asks for a 1st gear of 150 - 200 km/h, which launches much slower. Turn it off to use the manual **1st gear top speed (km/h)** window below instead. |
| **1st gear top speed (km/h)** | Manual window for the 1st gear in balanced mode when **Auto 1st gear from tire grip** is turned off (default 85 - 90). The fields are disabled whenever they are not used. |
| **Rolling start speed (km/h)** | Speed at which the rolling-start acceleration is measured (default 59, the game's rolling-start speed). |
| **Max Speed Metric** | Optional hard cap for challenges that require "Speed Metric <= N". Leave empty for no limit. The optimizer finds the best setup *below* the cap (balanced mode: best speed + launch under the cap; free mode: as close to the cap as possible). If the cap cannot be met with gear ratios alone it says so and shows the closest result. |

Under the hood it is a pattern search over all ratios with several starting points and a few thousand simulator evaluations, running in a background thread so the window stays responsive.

### What is and is not modeled
- Modeled: engine torque/power curve and redline, gearing, final drive, tire radius, mass (parts + driver), drag and rolling resistance, shift time, nitro (installed level: torque multiplier 1.5x, capacity 15 000 / 30 000 / 45 000 units, consumption 1 000 units per second), **turbo lag** and **tire grip / wheelspin / TCS / AWD split** (see below).
- **Not** modeled: tire wear over a race (assumes fresh tires), cornering / lateral grip, suspension squat/pitch dynamics (uses quasi-static longitudinal weight transfer), camber/toe/downforce, slipstream, road slope and skill-tree perks (for example perks that change nitro consumption or torque).
- The default rolling-start speed is 59 km/h (the speed the game starts the race at); you can change it in the field.
- The nitro values were read from the game's blueprint data; they are the base values, not verified against real races.

### Tire grip and traction
The game uses its own C++ tire/suspension model (`/Script/VehicleBehavior`) rather than Unreal Chaos Vehicles. The editor ports the straight-line traction limit from the game's code and Blueprints (`DA_BP_*`, `DT_TireDegradationInfo`, `BP_BaseVehicleX`, `BP_GameVehicle`, `USusModelComponent`, `UTireModelComponent`) and applies it to the **rolling-start** simulation and the **balanced optimizer** (never to Speed Metric or per-gear top speeds, which stay identical to the game's tune screen):
- Per-car grip (`1.45` for 162/164 cars; `SE3PCuMC` front `1.25`, `R35MCuEX` rear `1.35`), tire upgrade level (`Normal = 1.0` to `Level5 = 2.0`) and fresh compound (`Soft = 1.2`, `Medium = 1.1`, `Hard = 1.0`).
- Longitudinal weight transfer using `Wheelbase` and `CenterOfGravity` (normalized load clamped to `3.0`).
- Drivetrain torque split: FWD, RWD, and AWD center diff behavior (`TorqueBalane`, `ATTESA E-TS`, `DCCD`, `ACD`).
- TCS/TRC loop (`trc_adj_coef = 0.5`, `trc_time = 0.5 s` with TCS on; zero-force drop on wheelspin with TCS off).
See `docs/ANALISE-ADERENCIA.md` for full formulas, addresses and remaining uncertainties.

### Turbo lag
The game simulates the turbocharger as a spinning turbine: its speed rises with engine rpm and the intake/exhaust parts (`boost_rise_coef`), the boost pressure follows the turbine speed up to the car's maximum boost, the engine torque is scaled by the current boost, and the boost target drops to zero during every gear change. The editor ports that model (constants read from the game's executable) and applies it to the **rolling-start** time, the nitro rolling-start time and the balanced optimizer (the start gear, its rpm at the rolling-start speed and the boost at the GO are shown in the panel; the turbine is assumed to have been driven at full throttle for about 0.45 s before the GO, a value calibrated on in-game screenshots, because the HUD boost gauge reads positive only when the throttle is high), so turbo cars are no longer treated as fully boosted from the first meter. The panel shows how much time the lag costs.
It is **not** applied to the Speed Metric itself, because the game's tune screen computes that value with a fixed, fully boosted torque curve (so the number still matches the game). At full throttle the boost needs roughly 1 - 2 seconds to build at mid rpm, and it never reaches the maximum at low rpm. The model was decoded from the game's code and checked against two in-game screenshots of a BNR34 at the rolling start (59 km/h at about 5000 rpm with 0.17 bar, then 0.31 bar after 0.168 s), which it reproduces (0.34 bar); other cars have not been measured.
**Anti-lag** (only the level 9 engine): decoded from the game's code, it acts only when the throttle is below 10% and the scaled rpm is above 1500 (for example when you lift off): the turbine is then driven by `rpm_scaled * 0.2` instead of the throttle, and the blow-off valve does not dump the boost (a random effect event also fires, probably the exhaust pops). It does nothing at full throttle or in gear changes (the game does not close the throttle for them), so it does not affect the rolling-start, 0-150 or nitro figures and is not modeled. The engine part's index 7 (`boost_drag_coef`: 0.03 at levels 0-4, 0.025 at 5-6, 0.02 at 7-9) is confirmed in the executable (`SetTurboParameter` at `0x145b8a600` writing `+0x450`) as the turbine drag coefficient, and is used by the editor per PowerUnit level.

### Tune profiles (C1 / Wangan)
At the top of the Vehicle Setup tab, each car model can keep two saved profiles, **C1** and **Wangan**, and switch between them with one click. A profile stores the alignment, suspension, brake, LSD and torque balance values (wheel offset is left out; gear ratios are included only if you switch on "Include gear ratios when saving"). **Use C1 / Use Wangan** fills the fields, **Save current** stores what is on screen as that profile, **Undo** restores the values from before the last switch, and the status line tells which saved profile the current values match. After switching, press Save (or Apply Changes) to write it to the game. Profiles are stored by car code (for example `BNR34`) in `perfis_setup.json` next to the program (or the `.exe`); the file is personal and ignored by git. **Suggested** loads starting values for the car from `docs/AJUSTES-SUSPENSAO-DIFERENCIAL.md` (generated by `ferramentas/gerar_presets_suspensao.py` into `utils/suspension_presets.json`). They come from the car's physics and have **not been tested in the game**; toe (which the game code only uses for looks) and torque balance are left as they are.

### Game menus: units and valid values
The form shows the same numbers as the game's tune screen and only offers values the game accepts:
- **Camber** (-10 to +10), **ride height** (-5 to +5) and **wheel offset** (0 to 10) are shown divided by 10, like the game (save -30 = menu -3); **toe** is -5 to +5. They are pulldowns. Values already in the save that are not on a menu step (for example ride height -24) are kept as they are until you change them.
- **Tire width, aspect ratio, rim (inch)** and **brake disc scale** are pulldowns with the sizes the game allows for that car (`utils/tire_limits.json`, made from the game's car table by `ferramentas/extrair_limites_pneus.py`): rim from stock -N to +M inch, width from stock up to the car's maximum in steps of 5 mm, disc scale limited by the rim. The aspect ratio is not a free choice in the game: it is recomputed from width and rim to keep the stock outer radius, and the editor does the same when you change either. Cars without data keep free typing. Cars whose table has no width maximum (0) are offered +20 mm, which is an assumption.
- **TCS**, **ABS** and the plate **hyphen** are OFF / ON pulldowns. (The "Traction control" slider stays a plain box: the game never reads it.)
- **Pulling** is the game's "Tire width" slider on the alignment screen. It only goes down from 0 (0 to 60 here): the "stretched tire" look. The real width and rim are chosen on the game's Aero > Wheel screen, which is what the width and rim pulldowns mirror.

### Driving symptoms
The **Driving symptoms** panel (Vehicle Setup tab) turns "what the car does wrong" into setup changes: pick a symptom (understeer on entry / mid-corner / exit, oversteer on entry / exit, wheelspin, inside wheel spin, rear steps out or front locks when braking, too much roll, too stiff, bouncy, nose dive/squat, twitchy at high speed) and a strength (slight / moderate / strong), press **Suggest changes** to see each change with the reason, then **Apply to the fields** (nothing is written until you press Save; Undo restores the previous values). Rules depend on the drive layout (FWD / RWD / AWD, taken from the car's data) and values are kept inside the game's ranges. The directions come from the game's physics (see `docs/`); the step sizes are rules of thumb and are not tested in the game. Rules live in `utils/symptoms.py`.

### Gearing display
Each forward gear shows its top speed at the redline (like the game's tune screen). The **reverse gear** row shows the same estimate for reverse (the game itself does not show it). Long texts in the Vehicle Setup tab wrap at the real width of the middle column, so dragging the divider to widen it removes the extra line breaks.

### Language (English / Português do Brasil)
The **Language** button at the bottom of the left menu switches the whole interface between English and Brazilian Portuguese while the program is running (labels, tabs, buttons, tooltips, field explanations and messages). The choice is remembered in `preferencias.json` next to the program (git-ignored). Names that come from the game (car codes, tire compounds, LSD types, power-up levels) stay in English. Translations live in `utils/lang/pt_BR.py`; `python -I ferramentas/verificar_traducao.py <save.json>` lists any text that is still untranslated. To add a language, create `utils/lang/<code>.py` with `STRINGS` and `HELP`, and add it to `LANGUAGES` in `utils/i18n.py`.

### Field explanations
Hover over the name (or the box) of any setting in the Vehicle Setup tab to see what it does in the game: gear ratios, camber, spring, damper, damper balance, stabilizer, ride height, torque balance, LSD (preload, ratio, type, center), brake balance, TCS, ABS, wheel offset, tires and brake discs. The texts (`utils/setting_help.py`) are based on the decoded game code; where something is only common tuning advice or was not analyzed, the text says so. Settings that the game ignores (Traction control slider, Downforce) or that only change the look (Toe) are shown in gray with a note.

### Developer notes
- `utils/speed_metric.py`: simulator, `compute()` (Speed Metric etc.), `optimize()`, recommended-range helpers.
- `utils/car_physics.json`, `utils/tune_parts.json`: data extracted from the game files (per-car engine/drivetrain data; per-level part weight and effects).
- `utils/io.py` `get_car_tuning()`: reads the installed part levels of a garage car; `utils/car_setup.py`: reads/validates/writes the per-car settings.

Known limitation (also in upstream): the "Unlock vinyls/emblems/auras" patch raises `KeyError: 'UnlockAuras_0'` on saves that don't contain that key yet.

Always keep a backup of your save; the editor writes one automatically (see below). Close the game (and pause Steam Cloud sync) before editing, otherwise the game overwrites your changes.

## Features
<details>
<summary>Click this section to expand all features</summary>

## Functionality
This save game editor lets you edit several parts of user' data that contained in the game' save file. As of Early Access version of the game, this tool capable to edit player stats and adjust player' car performance upgrades from the simple GUI.

### Automatic Backup
The app automate backup process of your unmodified save file before saving new changes when you save the edit.  
Backup file located in `%LOCALAPPDATA%/TokyoXtremeRacer/Saved/SaveGamesBackup/`.  
Backup save file stored as `UserData_00.sav.bak`. To revert your save file after an edit, simply delete the `.bak` extension and replace your save file from the backup directory.

### Player Stats Edit

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-player_data.png"  width="650">

While in theory you can almost edit any value that exposed in UserData_00.sav, I limited (vars that can be edited) to several variables to encourage players play the game as intended. Variables that included in my Save Editor are the following:
- Max Money (Working, the displayed value on player garage shows your current Wallet perk value, just ignore it)
- Money (CP)
- Accumulated money (Acc. CP)
- BP point
- Win count
- Loss count
- Draw count
- Win streak count
- Player' total mileage
- Day counter
- Garage size

### Vehicle Add/Remove from Garage

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-vehicle_list.png"  width="650">

Added in v1.2.0, now you can add/remove any cars from garage. Chassis ID manually inputted to make the app more future proof and modded cars with custom ID compatible


### Vehicle Performance Upgrades

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-vehicle_upgrades.png"  width="650">

Based on tested and dump data, we know maximum upgrades levels for each type, then I tried to write the current owned upgrade levels into something player desired. Car' mileage also added (in case you want to quickly finish certain wanderers).

All vehicle upgrades type and car' mileage data are editable. Car (chassis) swap is possible!

- Tune part upgrade
- Vehicle chassis swap
- Engine Swap (Added in v1.2.0)
- Aura Swap (Added in v1.2.0)
- Vehicle mileage

### Vehicle Preset

Added in v1.2.0, it is possible to share your car preset as file and import car preset into other instance of car. This feature was under [Livery Tool](https://github.com/rafliard23/txr-livery-editor-py) and now merged into save editor. All data that shared in the preset file:

- Car body paint
- Body stickers/vinyls
- Rear wing/GT Wing stickers/vinyls
- Window stickers
- Cosmetic brakes in aero section
- Tire dimension data
- Wheel dimension data
- Equipped Aero parts
- Tuning upgrade level and engine swap data
- Tuning setting data

### Patch

Added in v1.2.0, some edit now fall in "Patch" category that mostly one time use. This includes:

- Unlock all vehicle in dealership
- Unlock all emblem/vinyls into Livery editor (useful for fresh new save)
- Force unlock Engine swap and Aura perk
- Wanderer "fix" to prevent soft lock (Kurosaki Bros rematch, and Betelguese; You need to battle them at minimum once)

### Tooltip

<img src="https://raw.githubusercontent.com/rafliard23/txr-use-py/refs/heads/main/img/txr_use-tooltip.gif"  width="650">

In addition for separate wiki, in-app now also feature tooltip for quick help for editing values.

</details>

## Disclaimer
- To ensure minimal damage, always make a backup before processing a file.
- This software released purely for educational purpose. Author is not responsible for any damage outside of intended purpose of this software.
- This software has no affiliation with Tokyo Xtreme Racer (2025), or Genki Co., Ltd.

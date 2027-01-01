<p align="center"><img src="img/icon.png" width="112" alt=""></p>
<h1 align="center">Shutoko Garage</h1>
<p align="center">Garage, tuning and save editor for <b>Tokyo Xtreme Racer 2025</b>, a game in the <b>Shutokou Battle</b> (首都高バトル) series.</p>
<p align="center"><a href="https://github.com/Ledzpg/shutoko-garage/releases/latest"><b>Download for Windows</b></a> · <a href="docs/manual.md">Manual</a> · <a href="docs/physics/README.md">How the game's physics work</a> · <a href="docs/map/README.md">The Shutoko map</a> · <a href="README.pt-BR.md">Português</a></p>

![Gears of a Skyline GT-R, with the speed of each gear, the Speed Metric and the result of the gear search](docs/img/gears.en.png)

Shutoko Garage opens your save, shows your cars the way the game does, and works out what each change does before you write anything: Speed Metric (the performance number the game gives each car), top speed, 0 to 150 km/h, power and torque.

## What it does

**Tunes your cars.** Gears, suspension, alignment, differential, brakes, tires and parts, limited to the values the game accepts. It searches for the best gears for the parts you have, suggests setups for C1 and Wangan, and tells you what to change when the car understeers, slides or hops.

![Parts of a car with power and torque curves for the installed parts](docs/img/parts.en.png)

**Paints and dresses them.** The car is drawn from the game's 3D model, and you turn it with the mouse to see it from any side. Factory and custom colors with metallic and matte, license plates checked against the game's own rules, and neon. When one car looks right, copy its color, wheels, neon and stickers to the others, within the limits of each.

![The car turning all the way around in the Look tab](docs/img/turn.en.webp)

![Look tab of a Skyline GT-R, with the car that turns with the mouse, its paint and its wheels](docs/img/paint.en.png)

![Neon with its type and color, and the buttons for logos and brand stickers](docs/img/neon.en.png)

**Changes the wheels.** 62 models from 11 makers, in 296 colors, picked by picture. You can run one wheel at the front and another at the rear, change the rim and the tire width within what the car accepts, and go back to the original wheels whenever you want.

![Front and rear wheels of a Skyline GT-R, with the choice of model, color and rim size, next to the license plate editor](docs/img/wheels.en.png)

**Shows every car in the game.** 150 cars with picture, spec sheet and stock power and torque curves. Pick a color and add one to your garage.

![Spec sheet of the RX-7 Type RZ with its power and torque curves](docs/img/catalog.en.png)

**Puts your garage in the order you want.** Drag the cars in the list, or sort them by maker, name or Speed Metric. The game shows them in the same order.

![Dragging a car to the top of the garage and then sorting it by maker](docs/img/order.en.webp)

**Gets you ready for each opponent.** 448 opponents, with where and when they show up. 43 of them only battle certain cars: the program shows which of yours qualify, adjusts one with a click, or adds the right car already set up, under the Speed Metric limit if you want, in the color you choose or with the look of a car you already have. The Speed Metric of the opponent's own car is there too, to compare with yours. The ones you have not beaten yet can go to a PDF table, to print or keep on the phone.

![Page of the wanderer Kumamoto License Plate, who only battles cars with a plate from Kumamoto](docs/img/opponents.en.png)

One of them wants 20 vinyls on the car. The program lines up logos of the teams and opponents you have beaten, and you pick which ones and which places stay empty.

![Twenty logos of beaten teams in a row on the sides of the car](docs/img/logos.en.png)

It also puts sponsor stickers on the doors, hood, rear wing (where the game allows it, with up to 10 vinyls) and windows, sized for each car, edits money, points and mileage, unlocks cars, vinyls, stickers and auras, exports and imports car presets, shares the whole look of a car as a design file that adapts to other models, and has a light theme. In English and Brazilian Portuguese.

## Install

1. Download `Shutoko.Garage.exe` from the [latest release](https://github.com/Ledzpg/shutoko-garage/releases/latest). It is a single file, with nothing to install.
2. Close the game and open the program. It finds your save by itself.

Windows may show a blue "Windows protected your PC" screen, because the file is not signed: click **More info**, then **Run anyway**. If you would rather not, [run it from the source code](docs/manual.md#running-from-the-source-code).

## Your save

- Nothing goes to the game until you press **Review and save**, which lists every change first.
- Each time it saves, the program checks that the game is closed, keeps a copy with date and time, and reads the new file back to check it. **More > Restore a copy** goes back to any of them.
- The numbers come from the game's own formulas. We compared the Speed Metric with the game's tuning screen 11 times, on three cars, and it matched to the second decimal every time.
- The opponent adjustments, plates, colors, neon and stickers follow the rules in the game's files, but not every one of them has been tried inside the game. If something is refused, please [open an issue](https://github.com/Ledzpg/shutoko-garage/issues).

## Extracting and editing car textures

A separate step-by-step guide shows how to get the liveries and other textures of 81 cars, most of them opponents' cars, out of the game as PNG files, and how to put an edited one back as a mod: [Extracting car textures](docs/extracting-car-textures.md). We tried one edited livery inside the game, and it worked. The program is not needed for this. You do need the game's encryption key, which the guide does not include.

## The Shutoko map

[![The rebuilt C1 at night](docs/map/images/01-c1-night-buildings.jpg)](docs/map/README.md)

We read the whole map from the game files: roads, the six parking areas, scenery, textures, materials, signs and 11,796 lights. [The map section](docs/map/README.md) has the explanations, the tables, a 3D model of the roads and the programs that extract and rebuild it. The picture was drawn by our own program from that data. It is not a game screenshot.

## Where it came from

Shutoko Garage started as a fork of [txr-use-py](https://github.com/rafliard23/txr-use-py), the save editor by Muhammad Rafli Ardiansyah (rafliard23). The fork began by supporting the current save format. Then came a simulator made from the game's own calculations, the gear search, setup suggestions, the car catalog, the opponents and a whole new interface. It is no longer just a simple save editor, so it became a project of its own. The original history and license are kept here.

## What is in each folder

| Folder or file | Contents |
| :--- | :--- |
| [`docs`](docs) | [Manual](docs/manual.md), [the game's physics](docs/physics/README.md), [the Shutoko map](docs/map/README.md) and [the car texture guide](docs/extracting-car-textures.md), in English and Portuguese |
| [`ui`](ui) | The screens of the program |
| [`utils`](utils) | Reading and writing the save, the calculations, the game data tables and the translation |
| [`img`](img) | Pictures the program shows: cars, wheels, auras, paint, logos and stickers |
| [`bin`](bin) | `uesave.exe`, which converts the save so that it can be read and written |
| [`ferramentas`](ferramentas) | The script that builds the `.exe` (*ferramentas* means "tools") |
| [`tests`](tests) | Tests of saving, the limits of the game, imported files and the window: `python -m unittest discover tests` |
| [`licencas`](licencas) | Licenses of the third-party components (*licencas* means "licenses") |
| [`gui.py`](gui.py) | Starts the program from the source code |
| [`Abrir Shutoko Garage.bat`](Abrir%20Shutoko%20Garage.bat) | The same with a double click, installing the libraries that are missing |

## Credits

- [rafliard23](https://github.com/rafliard23/txr-use-py), for the original program.
- [uesave](https://github.com/trumank/uesave) by Truman Kilen, which reads and writes the save, and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter), for the interface.
- [txr25info](https://ddm999.github.io/txr25info/cars) by ddm999 and the [Tokyo Xtreme Racer Wiki](https://tokyoxtremeracer.fandom.com/), for car data and pictures.
- [Simple Icons](https://simpleicons.org/), for several maker logos.

Car pictures, team and opponent logos, the stickers of the companies made up for the game and game data are © Genki. Car names, the logos of car makers and of parts makers belong to their owners. This is a fan project, not affiliated with or endorsed by Genki. The code is under the [MIT license](LICENSE); other licenses are in [licencas](licencas).

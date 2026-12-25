# Manual

[Português](manual.pt-BR.md) · [Back to the start](../README.md)

## Garage

Your cars are on the left, with the Speed Metric of each. Click one to open it; the numbers at the top follow everything you change. **Ctrl+Z** undoes, one step at a time.

- **Gears.** Each gear with its speed. The thick part of the bar is the range the game recommends; a value outside it changes color. **Find the best gears** has two goals: *Balanced* and *Highest Speed Metric*. The suggested ratio and speed of each gear appear beside the current ones, and as a dashed line on the chart, before anything changes. [How it works](physics/optimizer.md).
- **Suspension**, **differential and brakes**, **tires.** The same numbers and limits as the game's menus. *What is the car doing?* turns a symptom, such as understeer when braking, into changes. The C1 and Wangan profiles fill in a starting point for the car, or keep your own.
- **Parts.** Level of each part, with two figures of power and torque: *Game's garage*, the number the game shows, which counts the turbo as always full, and *From a standstill*, an estimate with the throttle floored, counting the time the turbo takes to fill. The lines draw the second one. White is 1st gear, gray is 2nd, dashed is 1st as it is in the save. Point at the chart to see the turbo pressure at each rpm.
- **Look.** Factory and custom colors, metallic and matte. The plate editor follows the game's rules for each kind of car and region, and **Fix the plate** corrects one the game would refuse.
  - **Neon.** The 15 types of the game, described in words and moving on the drawing the way they do in the game, and its 17 colors. Keep the box checked to use the same at the front, on the sides and at the rear, or set each place on its own. Two of the types (5 and 11) pick the colors by themselves.
  - **Copy to other cars.** Gives other cars of your garage the body color, wheels, neon and stickers of this one; you choose what goes and to which cars. Rim and tire go to the closest size each car accepts. What cannot be copied is listed at the end: original wheels only exist for their own car, rival cars do not take custom colors, some stickers are not accepted by every maker, and rear wing vinyls stay behind because each car has its own wing. One Ctrl+Z undoes it on all the cars.

**Car options** has mileage, chassis, engine and aura swaps, presets to export and import, and removing the car.

## Cars of the game

All 150 cars, with search. From the sheet you can add the car to your garage, with the color already chosen.

## Opponents

*Demanding* lists the 43 who only battle certain cars. Each page shows the requirement, where and when the opponent shows up, your record, and your cars:

- **Ready to battle:** it meets the requirement.
- **Adjust this car:** changes only what is missing, such as the plate region or the neon. Ctrl+Z undoes it.
- **Logos on the sides:** for the opponent who asks for 20 vinyls, pick a layout and the program lines up logos of teams and opponents you have beaten in this save, at the smallest size (10%). You can choose which ones go and turn them upside down. The body holds 40 vinyls.
- **Add the right car:** for requirements no adjustment can solve, such as a model or a drivetrain. The car goes in with the best parts the opponent accepts.

Opponents also have a Speed Metric limit, but the game only enforces it in the **MASTER-TUNE** mode. Turn on **Count the limit** to have it considered; adjusting then lowers the engine level and changes the final gear.

For neon and for the INFINITY and DESIRE stickers, the English text in the game says the opposite of what it checks. The program follows the check, which matches the Japanese text.

## Player and Unlocks

CP, BP, garage slots, mileage, wins, losses, draws, winning streak and day. Unlocks only add things; nothing you have is taken away.

## Saving

**Review and save** lists the changes and writes them. The game must be closed. Before each save a copy goes to `%LOCALAPPDATA%\TokyoXtremeRacer\Saved\SaveGamesBackup`, and **More > Restore a copy** brings one back.

If the game writes the save while the program is open, you are asked what to do before anything is replaced.

## Running from the source code

You need Windows and [Python 3](https://www.python.org/downloads/).

1. Download the code and unpack it.
2. Get `uesave.exe` **0.6.2** from the [uesave releases](https://github.com/trumank/uesave/releases/tag/v0.6.2) (file `uesave_cli-x86_64-pc-windows-msvc.zip`) and put it in a folder called `bin`, inside the project. Newer versions write a different format and do not work.
3. Open `Abrir Shutoko Garage.bat`. The first time, it installs the two libraries it needs, `customtkinter` and `pillow`.

To build the single-file program: `pip install pyinstaller`, then `python ferramentas/gerar_exe.py`.

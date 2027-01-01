# Manual

[Português](manual.pt-BR.md) · [Back to the start](../README.md)

## Garage

Your cars are on the left, with the Speed Metric of each. Click one to open it; the numbers at the top follow everything you change. **Ctrl+Z** undoes, one step at a time, and **Ctrl+Y** redoes.

To change the order of the cars, drag one up or down in the list, use **Alt+↑** and **Alt+↓**, or open **Order**, which also sorts by maker, name or Speed Metric. Once you save, the game shows the cars in the same order. It goes by the number of each car, so the numbers are handed out again; nothing else in the cars changes.

- **Gears.** Each gear with its speed. The thick part of the bar is the range the game recommends; a value outside it changes color. **Find the best gears** uses the parts the car has and has two goals: *Balanced*, for the whole map, and *Highest Speed Metric*. The suggested ratio and speed of each gear appear beside the current ones, and as a dashed line on the chart, before anything changes; **Close** leaves the suggestion and keeps your gears. **Undo** and **Redo**, above 1st gear, go through what you changed since you opened the program. [How it works](physics/optimizer.md).
- **Suspension**, **differential and brakes.** The same numbers and limits as the game's menus. *What is the car doing?* turns a symptom, such as understeer on corner entry, into changes. If you would rather not set value by value, there are ready profiles:
  - **C1** and **Wangan** come from a simulation on the game's roads, with their corners, slopes and [traffic](physics/traffic.md). The setup depends on the parts the car has now, so press it again when you fit better ones. With a level 1 gearbox or better the gears change too: the program simulates a battle with the parts installed, which takes a few seconds. They are the same in both profiles and suit the whole map, with a quick launch when the battle starts and top speed for the Wangan. These setups have not been tested inside the game yet.
  - **Your own** are kept for every car of that model.
  - **grey** loads the suspension, differential, brake and alignment values, wheel offset included, of [the guide by grey](https://steamcommunity.com/sharedfiles/filedetails/?id=3576069208) on Steam, for the cars it covers. Some have half steps, such as −2.5, which the game's menu cannot set.
- **Tires.** There is one compound for the four wheels, as in the game. The page shows how many km each compound lasts on the C1 and on the Wangan before it starts to lose grip, with the parts of the car. [How tires wear](physics/grip.md#wear).
- **Parts.** Level of each part, with two figures of power and torque: *Game's garage*, the number the game shows, which counts the turbo as always full, and *From a standstill*, what the engine gives with the throttle floored, counting the time the turbo takes to fill. The lines draw the second one. White is 1st gear, gray is 2nd, dashed is 1st as it is in the save. Point at the chart to see the turbo pressure at each rpm.
- **Look.** At the top is the car itself, drawn from the game's 3D model, from both sides, the front, the rear and above, with its paint, wheels, body parts and stickers. Drag it with the mouse, or use the arrow keys, to turn it all the way around and see it from the road up to right above the roof. The pictures for that are large (8 to 35 MB for each car), so the program downloads them from this project's GitHub page the first time you open the Look tab of a car, and keeps up to 900 MB of them. The size shows under the car while it downloads, and you can turn these downloads off in the **More** menu. Without internet, the car still shows from its five fixed sides. Factory and custom colors, metallic and matte. The plate editor follows the game's rules for each kind of car and region, and **Fix the plate** corrects one the game would refuse.
  - **Neon.** The 15 types of the game, described in words and moving on the drawing the way they do in the game, and its 17 colors. Keep the box checked to use the same at the front, on the sides and at the rear, or set each place on its own. Two of the types (5 and 11) pick the colors by themselves.
  - **Wheels.** Pick them by picture, at the front, at the rear or both. The buttons beside the model change the rim size, with the car in sight, and the tire profile follows. The original rim of the car is shown in blue.
  - **Logos on the sides.** Lines up logos of the teams and opponents you have beaten: 10 or 20 a side, or up to 40 on one side, left or right, in 1 to 4 rows, as many as the car has room for. They can be the same on both sides. The order starts at the front of the car on each side, so the two sides mirror each other. The body holds 40 vinyls, and that limit belongs to the game. When opened from the Look tab on a car with a usable rear wing, you can also switch to **Rear wing** to place a row of logos there (up to the wing's own limit of 10 vinyls, separate from the 40 on the body). Click a logo in the drawing to leave its place empty, for example to keep room for another vinyl: the next logos move along to the places that are left. Click an empty place to fill it; if no logo is left over, the last one moves there. With the same logos on both sides, the other side follows. Right-click a logo to change only that one. If the car already has logos on the sides, the window opens with them in place, in the same arrangement; when they are not in one of the arrangements, the **As on the car** tab keeps each one where it is. The logos to choose from are listed in groups: teams, bosses and wanderers. They can also be listed all together, as their owners show up in the game, with wanderers placed by how strong they are. If you choose fewer logos than places, the others stay empty, unless you tick the box that repeats the logos.
  - **Brand stickers.** Sponsor stickers in the tuning style of the early 2000s, with the brands that exist in the game. Size and place are worked out from the measures of each car, and the picture shows them to scale; the places come from a table with the profile of each chassis, which keeps them inside the door and the hood. Click a sticker to change its brand or to leave its place empty; the place stays outlined, and a click fills it again.
    - *Doors:* stickers of the same size in an L: a column of 5 by the front line of the door and a row of 4 along the bottom, or only one of the two. Small doors take a line or a column less, and on the Dyna truck the row goes under the window. Each side can have its own brands or repeat the other.
    - *Hood:* one column in the center, larger by the windshield, or two smaller columns along its side edges, with the same brands on both or not.
    - *Rear wing:* one large brand in the center, a row of 2 to 5, with the endplates, or on the endplates only, depending on the wing fitted on the car. The dialog uses higher-resolution close-ups rendered from the game's 3D model. The button is disabled, with an explanation, when the fitted wing does not accept vinyls in the game (material without decal response) or is too small. Rear wing stickers have not been tested inside the game yet.
    - *Windows:* each car has its own places on the side and rear windows, up to ten. On a few cars the game puts two of them partly over each other, and the program warns you. The parts makers (BBS, Enkei, RAYS and others) only exist as window stickers; on the body the game has its own fictional companies. There is no place on the windshield, and some opponents' cars have none at all.
    - Brands of one color take the color you choose. The first one is picked to stand out on your paint or carbon hood, there is a warning when a color can hardly be seen, and **Only change the color** repaints the ones already there. Body stickers count towards the 40 vinyls of the body, rear wing stickers towards the 10 vinyls of the rear wing, and window stickers do not count towards either.
  - **Copy to other cars.** Gives other cars of your garage the body color, wheels, neon, aura and stickers of this one; you choose what goes and to which cars. Rim and tire go to the closest size each car accepts. What cannot be copied is listed at the end: original wheels only exist for their own car, rival cars do not take custom colors, some stickers are not accepted by every maker, and some vinyls may have no good place on the other car. On another model, vinyls are moved and resized to follow its shape. One Ctrl+Z undoes it on all the cars.
- **Designs.** Takes the look of a car to a file, to share it, and brings in the ones other people made. The car is drawn with every vinyl on it, from both sides, the front, the rear and above.
  - **Export design** writes a small `.sgdesign` file with the color, wheels, body parts, neon, aura, vinyls and stickers. The name of the design and its author are up to you. The license plate only goes if you ask for it, and settings, performance parts and your data never do.
  - **Import design** shows the design on your car before anything changes, and you choose what to use. On the same model everything stays exactly where it was. On another one, the program moves and resizes the vinyls to follow the shape of that car: it knows where the paint, windows, wheels, lamps and plate of each model are, keeps groups together, and leaves out, telling you how many and why, the vinyls with no good place there. The game only shows vinyls on paint, so one made for the roof stays out on a car with a carbon, plastic or fabric roof. Body parts only go to the same model. Rim and tire sizes come unchecked, because they also change the grip. Anything in the file the game does not have is left out, and a wheel size the car cannot have goes back to the original one.
  - Vinyls you have not unlocked yet showed up normally when we tried them in the game.
  - The game throws each vinyl on the car like a projector, so one put on the front stretches on a slanted hood. The program does not put a vinyl on slanted bodywork when it was not already on it in the original.

On some cars, such as those of rivals, the game does not let you change gears or settings. The program warns you and asks before changing one of them. If you go ahead, the C1 and Wangan profiles work on them too, once the car has at least a level 1 suspension or differential. **Restore original settings** gives these cars back the gears, suspension, differential, brakes, engine, parts and tires the game hands them over with; on the R35 T-spec, only the settings, because the game lets you change its parts. The paint, the wheels and the stickers stay. In the Look tab, **Restore original look** does the same with the appearance of rivals' cars: paint, plate, wheels, tire sizes, brakes, ride height, camber, neon, vinyls and stickers. The plate comes from the oldest backup that has the car.

**Car options** is where you change the mileage, swap the chassis, engine or aura, export and import presets, and remove the car. A preset is only taken whole: when it lacks something or has a value the game does not have, nothing changes. For the aura you choose the type first and then the color, and it moves over a drawing of your own car. The drawing is approximate: it uses the textures and colors of the game, but the game builds the effect live.

## Cars of the game

All 150 cars, with search. From the sheet you can add the car to your garage, with the color already chosen.

## Opponents

*Demanding* lists the 43 who only battle certain cars. A check marks the ones you have already beaten. Each page shows the requirement, where and when the opponent shows up, your record, and your cars:

- **Speed Metric of this car:** worked out with the same formula as your cars, from the parts, engine and final gear the game gives that opponent, so you can compare it with yours. In MASTER-TUNE【HARD】 the opponents have other parts, and that number appears next to it.
- **When this opponent shows up:** a check marks what you have already done. For counts, distances and times, you see where your save stands, such as teams beaten or visits to a parking area.
- **Ready to battle:** it meets the requirement.
- **Adjust this car:** changes only what is missing, such as the plate region or the neon. Ctrl+Z undoes it.
- **Logos on the sides:** for the opponent who asks for 20 vinyls, the same window as in the Look tab, to line up logos of teams and opponents you have beaten in this save, at the smallest size (10%). You can choose which ones go and turn them upside down.
- **Add the right car** (or **Add car**, when there is no requirement): opens the list of cars that can battle this opponent, for you to choose which one to create. When only one model is accepted, it goes straight to it. The car goes in with the best parts that the opponent accepts **and that you have already unlocked in the perks**, and only with the settings those parts open.
  - **Choose the color:** the same factory and custom colors as in the spec sheets. **Copy the look of a car** takes the body color, wheels, neon, aura and stickers from a car you already have; you choose which car and which of them. What the opponent asks for is put on afterwards.

**Export PDF**, below the list options, makes a table of the opponents you have not beaten yet: what each one asks for, including what you still have to do for them to show up, the Speed Metric, where they show up and, when it is the case, on which days. You choose which ones go (demanding, wanderers or everyone), the order (by place, by name or from the lowest Speed Metric) and a light page, to print, or a dark one, for the screen.

Opponents also have a Speed Metric limit, but the game only enforces it in **MASTER-TUNE【HARD】**, the regulation chosen when a NEW GAME+ starts. The program reads in the save whether you are in it. If you are, cars over the limit show in red and a warning opens when you pick one; adjusting lowers the engine level and changes the final gear. In any other save the limit does not apply, and **Count the limit** lets you consider it anyway.

For neon and for the INFINITY and DESIRE stickers, the English text in the game says the opposite of what it checks. The program follows the check, which matches the Japanese text.

## Player and Unlocks

CP, BP, garage slots, mileage, wins, losses, draws, winning streak and day. Unlocks only add things; nothing you have is taken away.

## Saving

**New versions.** The version is under the program's name. When it opens, the program asks GitHub whether there is a newer one and, if so, shows a notice with a button to the download page. **Skip this version** silences the notice until the next one; the text under the name still opens the page. Nothing about you or your save is sent, and without internet the program works the same.

**Review and save** lists the changes and writes them. The game must be closed. Before each save a copy goes to `%LOCALAPPDATA%\TokyoXtremeRacer\Saved\SaveGamesBackup`, and **More > Restore a copy** brings one back.

If the game writes the save while the program is open, you are asked what to do before anything is replaced.

## Running from the source code

You need Windows and [Python 3](https://www.python.org/downloads/).

1. Download the code and unpack it.
2. Open `Abrir Shutoko Garage.bat`. The first time, it installs the libraries it needs: `customtkinter`, `pillow`, `reportlab` and `fonttools`.

The save converter already comes in the `bin` folder: it is [uesave](https://github.com/trumank/uesave/releases/tag/v0.6.2) 0.6.2, by Truman Kilen, under the MIT license. Do not replace it with a newer version, which writes a different format and does not work.

To build the single-file program: `pip install pyinstaller`, then `python ferramentas/gerar_exe.py`.

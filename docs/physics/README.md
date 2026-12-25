# How the car physics work

Tokyo Xtreme Racer 2025 does not use the ready-made vehicle physics of Unreal Engine. It has its own, and these pages explain them, from what we found by reading the game's files and program. Each page starts with an explanation in plain words, with no math beyond school level. At the end come the game's formulas, the function names, the values of each part and what the code analysis showed.

1. [Speed Metric](speed-metric.md): what the number means and how the game gets to it
2. [Engine, turbo and nitro](engine-and-turbo.md): where the torque comes from, and why boost takes time
3. [Grip](grip.md): how much force a tire can take, wheelspin, TCS and all-wheel drive
4. [Suspension and alignment](suspension.md): springs, dampers, anti-roll bars, camber and toe
5. [Brakes, differential and air](brakes-differential-aero.md): stopping distance, LSD, drag, downforce and slipstream
6. [Traffic](traffic.md): how many cars appear, where, how far apart and how fast
7. [What does nothing](what-does-nothing.md): settings with no effect, and a few slips in the game's code
8. [How the gear search works](optimizer.md): this one is ours, not the game's

## What the analysis found

| Topic | What the code shows | Formulas |
| :--- | :--- | :--- |
| Speed Metric | It is a straight-line run at 60 steps per second. Grip, turbo and nitro do not count. | [see](speed-metric.md#formulas-and-code-analysis) |
| Turbo | The turbine has its own speed, and the pressure is the square of it. | [see](engine-and-turbo.md#formulas-and-code-analysis) |
| Tires | The rear gets 1.4 times the sideways grip of the part, and the front 1. Cars tend to understeer. | [see](grip.md#formulas-and-code-analysis) |
| Suspension | A damper at 0 is already the critical damping. The bar moves no weight between tires. | [see](suspension.md#formulas-and-code-analysis) |
| Brakes | The front does 80 to 87% of the work. Heat takes no braking away. | [see](brakes-differential-aero.md#formulas-and-code-analysis) |
| LSD | A better part only reacts faster. The strength comes from the menu. | [see](brakes-differential-aero.md#differential) |
| Slipstream | It cuts up to 70% of the drag and reaches 1 second. | [see](brakes-differential-aero.md#slipstream) |
| Traffic | Cars do not change lanes. Horn and traffic jams are off. | [see](traffic.md#formulas-and-code-analysis) |
| Settings with no effect | Seven settings and systems the physics ignores. | [see](what-does-nothing.md#formulas-and-code-analysis) |

## How we read the game

A good part of the physics is in the *Blueprints*, the scripts of Unreal Engine, and the rest is in the game's program. We read both and redid the math outside the game. The names in `code letters` are the ones the game itself uses, typos included, such as `TorqueBalane`. `BP_GameVehicle` and `BP_BaseVehicleX` are the car, and `BPFL_SelectedCar` is where the parts become numbers.

In the formulas the units are meters, seconds, kilograms and newtons, unless the page says otherwise.

## How sure we are

- **Read in the code.** Most formulas and tables here. They were taken from the game itself, versions 1.5 and 1.6.
- **Checked against the game's screen.** The Speed Metric matched in all 11 readings, to the second decimal, on three cars: Fairlady Z (Z33), Skyline GT-R (BNR34) and Sprinter Trueno (AE86).
- **Calculated.** Where a page says "in our simulator", the result comes from these same formulas, always with new tires.

A game update can change any of this. The simulator is in [`utils/speed_metric.py`](../../utils/speed_metric.py).

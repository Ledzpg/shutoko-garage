# How the car physics work

Tokyo Xtreme Racer 2025 does not use the ready-made vehicle physics of Unreal Engine. It has its own, and these pages explain them, from what we found by reading the game's files and program. No math beyond school level is needed.

1. [Speed Metric](speed-metric.md): what the number means and how the game gets to it
2. [Engine, turbo and nitro](engine-and-turbo.md): where the torque comes from, and why boost takes time
3. [Grip](grip.md): how much force a tire can take, wheelspin, TCS and all-wheel drive
4. [Suspension and alignment](suspension.md): springs, dampers, anti-roll bars, camber and toe
5. [Brakes, differential and air](brakes-differential-aero.md): stopping distance, LSD, drag, downforce and slipstream
6. [Traffic](traffic.md): how many cars appear, where, how far apart and how fast
7. [What does nothing](what-does-nothing.md): settings with no effect, and a few slips in the game's code
8. [How the gear search works](optimizer.md): this one is ours, not the game's

## How sure we are

- **Read in the code.** Most formulas and tables here. They were taken from the game itself, versions 1.5 and 1.6.
- **Checked against the game's screen.** The Speed Metric matched in all 11 readings, to the second decimal, on three cars: Fairlady Z (Z33), Skyline GT-R (BNR34) and Sprinter Trueno (AE86).
- **Calculated.** Where a page says "in our simulator", the result comes from these same formulas, always with new tires.

A game update can change any of this. The simulator is in [`utils/speed_metric.py`](../../utils/speed_metric.py).

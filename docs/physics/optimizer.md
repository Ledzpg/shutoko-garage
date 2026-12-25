# How the gear search works

[Contents](README.md) · Previous: [What does nothing](what-does-nothing.md)

This part is not from the game. It is how Shutoko Garage uses the rules in the other pages to look for better gears.

## The idea

The program can drive the car on paper in a few milliseconds. So it tries: it changes one gear a little, drives again, and keeps the change if the result is better. It starts from several sets of gears and takes smaller and smaller steps. Everything is worked out on the spot, with the parts the car has, in any combination: a level 9 engine with everything else at level 3, for example.

## Two goals

- **Highest Speed Metric** looks only at the number. It may end up with a 1st gear so short that it would spin, because the [Speed Metric](speed-metric.md) does not see grip.
- **Balanced**, the default, looks for one set that suits the whole map, because opponents show up everywhere. The program simulates a battle and keeps the gears that finish it first:
  1. the launch from 59 to 150 km/h, the way battles start, with the turbo filling up, nitro, gear changes and spinning tires;
  2. plus 5 km flat out, half at the pace of the C1 and half at that of the Wangan, with the corners, slopes and braking of each road.

  Gears that are too short lose on the Wangan, and gears that are too long lose at the launch. The C1 and Wangan buttons use the same calculation, which is why both give the same gears.

## The rules it follows

- Every gear stays inside what the game allows and, unless you choose otherwise, inside the range it recommends.
- **Every gear has a job.** 1st gear goes past the speed the battle starts at, and each gear reaches at least 3% more than the one before.
- **The simulation picks 1st gear.** One that is too short spins and loses time at the launch. A car can have more than one good 1st gear, so the search starts from ten of them, between 68 and 190 km/h, and follows the best six. If you prefer, clear the option and give your own limits.
- **It does not replace good with worse.** If your gears already beat what it found, nothing changes.
- **Speed Metric limit.** For opponents with a limit, it can stay under a number you choose.

## Cars for an opponent with a limit

When it sets up a car to stay under a limit, the program keeps the best tires, brakes, suspension and body, because grip and brakes do not count for the number. Then, with the original gears, it tries each engine level with several final gears, and picks the pair that covers the first 3 km in the least time.

## What it does not know

The calculation uses new tires and has no traffic. Corners follow a simple rule, from the grip of the front tires and the weight. Over 40 random combinations of car and parts, the battle time came out 1% to 4% shorter than in our full simulator. That hardly changes the choice: in 10 cases, the gears from the program lost at most 0.4% to a search done in the full simulator. The numbers on screen are close, but the road has the last word.

## Formulas

The balanced search looks for the shortest time in a 5 km battle, with `p` the seconds per kilometer on each road:

```math
t_{battle} = t_{59 \rightarrow 150} + 2.5 \cdot (p_{C1} + p_{Wangan})
```

The roads are stored in stretches of 25 m, with the slope and the speed a reference car takes each corner at. The program adjusts it to your car:

```math
v_{corner} = v_{ref} \cdot \left(\frac{g}{1.5}\right)^{0.53} \cdot \left(\frac{m}{m_{best}}\right)^{-0.28}
```

`g` is the sideways grip of the front tires (1.5 at the best level), `m` the weight with your parts and `m_best` the weight with the best ones. Before each corner it brakes in time:

```math
v_{before} = \min\left(v_{corner},\ \sqrt{v_{after}^2 + 2 \cdot a_{brake} \cdot 25}\right)
```

Between corners it uses the same formulas for [push, drag and rolling](speed-metric.md#formulas-and-code-analysis) as the game, with the push limited by [grip](grip.md#formulas-and-code-analysis) and the slope added.

A set of gears loses points when 1st does not go past 65 km/h, when a gear does not reach at least 3% more than the one before, or when the ratio falls by more than 1.5 times between two gears. Differences under 0.03 s do not change your gears.

The code is in [`utils/road_gears.py`](../../utils/road_gears.py).

---

[Contents](README.md) · Previous: [What does nothing](what-does-nothing.md)

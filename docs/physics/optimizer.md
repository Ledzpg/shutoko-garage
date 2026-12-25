# How the gear search works

[Contents](README.md) · Previous: [What does nothing](what-does-nothing.md)

This part is not from the game. It is how Shutoko Garage uses the rules in the other pages to look for better gears.

## The idea

The program can drive the car on paper in a few milliseconds. So it tries: it changes one gear a little, drives again, and keeps the change if the result is better. It starts from several sets of gears, continues from the best three, and takes smaller and smaller steps, down to 0.001, the same step as the game.

## Two goals

- **Highest Speed Metric** looks only at the number. It may end up with a 1st gear so short that it would spin, because the [Speed Metric](speed-metric.md) does not see grip.
- **Balanced**, the default, also counts how the car drives. It takes points off for uneven gaps between gears and for a 1st gear the tires cannot hold, and looks at the time from 59 to 150 km/h, the way battles start. It accepts a slightly lower number when the launch gets clearly better.

## The rules it follows

- Every gear stays inside what the game allows and, unless you choose otherwise, inside the range it recommends.
- **1st gear from grip.** It works out how short 1st gear can be before the tires let go, with your tires, drivetrain and TCS, and never makes it longer than 115 km/h.
- **It does not replace good with worse.** If your gears already beat what it found, nothing changes.
- **Speed Metric limit.** For opponents with a limit, it can stay under a number you choose.

## Cars for an opponent with a limit

When it sets up a car to stay under a limit, the program keeps the best tires, brakes, suspension and body, because grip and brakes do not count for the number. Then it tries each engine level with several final gears, and picks the pair that covers the first 3 km in the least time.

## What it does not know

The launch is in a straight line, with new tires, and does not model the car's body moving on its suspension. The numbers on screen are close, but the road has the last word.

# Brakes, differential and air

[Contents](README.md) · Previous: [Suspension and alignment](suspension.md) · Next: [Traffic](traffic.md)

## Brakes

Each brake level has a target: the distance to stop from 100 km/h.

| Level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Meters | 35 | 33 | 31 | 29 | 27 | 25 |

The game works out the force for that, `mass × speed² ÷ (2 × distance)`, and shares it between the axles. It is still the tire that stops the car: a force above the [grip](grip.md) only locks the wheel.

- **Brake balance** goes from −10 to 0 on each axle and only takes force away: 0 is 100%, −10 is 60%.
- **ABS** holds the wheel at 80% of the tire's limit. It never locks, but gives up a fifth of the force.
- **Heat** makes the discs glow and squeal, and nothing else. There is no fade.

## Limited-slip differential

An open differential gives both wheels the same torque, so the one with less grip sets the limit for both. An LSD lets the other wheel take more. With a lock of L, it can get up to

> **(1 + L) ÷ (1 − L)** times the torque of the weaker wheel

![How many times more torque the wheel with grip can get, by lock](../img/lsd.en.svg)

- **Ratio** (*Lock* in the program) is the lock at full throttle, and **initial torque** (*Pre-load* in the program) is how much of it is there from the start.
- **1 way** locks only when accelerating. **1.5 way** also locks off the throttle, by half. **2 way** locks fully in both.
- **On two-wheel drive cars, initial torque 0 turns the LSD off**, whatever the ratio is. Use at least 1.

A better LSD part reacts faster: from 0.5 s with the original to 0.1 s with the best. **It does not make the lock stronger.** The game has a multiplier for that, but it is 1 at every level: the strength of the lock comes only from the menu settings.

## Air

- **Drag** grows with the square of speed. Double the speed, four times the drag. The Body upgrade cuts it by up to 25%.
- **Downforce** comes only from the Body upgrade, from level 3 on, and is strongest at level 5. Without it every car has a slight lift.
- **Wings, bumpers and skirts** are looks only. None of them changes drag or downforce.
- **Slipstream** reduces the drag, and takes the downforce with it: be careful in fast corners right behind someone.

# Engine, turbo and nitro

[Contents](README.md) · Previous: [Speed Metric](speed-metric.md) · Next: [Grip](grip.md)

Each car has two torque curves in the game's files: without boost and with full boost. What reaches the wheels sits between them, depending on the turbo pressure at that moment.

![Torque of the Skyline GT-R: at full boost, and what the turbine can hold at each rpm](../img/torque.en.svg)

Parts multiply these curves. Intake and exhaust have two values each: a higher one when their level fits the engine's level, and a lower one when it does not. The best exhaust, for example, gives +15% with engine 8 or 9, and +12% with any other.

Power is only another way to read the same curve: `power (PS) = torque (kgf·m) × rpm ÷ 716.2`.

## The turbo

The turbine is a wheel that takes time to speed up. In every step the exhaust pushes it, its own drag holds it back, and

> **pressure = 1.5 × 10⁻¹⁰ × (turbine speed)²**

up to the limit of the wastegate. Because of the square, a turbine at half speed gives only a quarter of the pressure. That is turbo lag.

![Turbo pressure over time after the start](../img/turbo.en.svg)

- **Better engines have a freer turbine.** Its drag is 0.03 up to engine level 4, 0.025 at 5 and 6, and 0.02 from 7 on.
- **Intake and exhaust fill it sooner.** They multiply how fast it speeds up, by the square root of their value.
- **Pressure is zero during a shift**, so a setup with fewer shifts keeps the turbo alive.
- **Anti-lag** exists only at engine level 9, and only works with the throttle almost closed. It helps out of corners, not at the start.

Battles start rolling at 59 km/h. We measured the pressure at that moment only on the Skyline GT-R, so the launch time of other turbo cars is a good estimate and not an exact number.

## Nitro

Nitro multiplies torque by 1.5 while it is open. The three bottles last 15, 30 and 45 seconds, and weigh 10, 15 and 20 kg. It does not count for the Speed Metric.

## Heat

Higher engine levels heat oil and water more, and the intake cools them back. Driving in someone's slipstream cuts the air to the radiator in half. When a warning light comes on, the engine goes into a protection mode.

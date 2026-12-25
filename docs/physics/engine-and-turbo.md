# Engine, turbo and nitro

[Contents](README.md) · Previous: [Speed Metric](speed-metric.md) · Next: [Grip](grip.md)

Each engine level has one torque curve in the game's files, with the turbo full. From it the game makes a second curve, without boost, by dividing the torque by (1 + maximum pressure). What reaches the wheels is a mix of the two, and the more pressure, the more of the full curve:

> **share of the full curve = (1 + pressure now) ÷ (1 + maximum pressure)**

In engines without a turbo both curves are the same.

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
- **Anti-lag** exists only at engine level 9, and only works with the throttle almost closed and the engine above 1,500 rpm. It keeps the turbine from stopping, which helps out of corners and at the start.

## How battles start

Battles start with the car already moving. The game puts it on the road at 60 km/h and counts 3 seconds. During the countdown the autopilot drives, with the throttle almost closed. When GO appears the car is at about 59 km/h and the turbo is empty. Only a level 9 engine already has some pressure, thanks to anti-lag: about 0.15 bar on the Skyline GT-R, and more on cars that reach GO at higher rpm.

**There is a push for those who press the throttle at the right time.** If you *start* to accelerate in the first 0.2 seconds after GO, you get 5.4 km/h at once and 1,000 CP. What counts is the moment the throttle leaves zero. If you were already holding it during the countdown you get nothing: let go, and press again at GO. Some rivals know how to do it too.

## Nitro

Nitro multiplies torque by 1.5 while it is open. The three bottles last 15, 30 and 45 seconds, and weigh 10, 15 and 20 kg. It does not count for the Speed Metric.

## Heat

Higher engine levels heat oil and water more, and the intake cools them back. Driving in someone's slipstream cuts the air to the radiator in half. When a warning light comes on, the engine goes into a protection mode: torque and the rev limit fall to 70%, and the maximum turbo pressure is cut in half.

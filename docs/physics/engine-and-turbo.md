# Engine, turbo and nitro

[Contents](README.md) · Previous: [Speed Metric](speed-metric.md) · Next: [Grip](grip.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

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
- **Anti-lag** exists only at engine level 9, and only works with the throttle almost closed and the engine above a certain speed, about 2,400 rpm on the Skyline GT-R. It keeps the turbine from stopping, which helps out of corners and at the start.

## How battles start

Battles start with the car already moving. The game puts it on the road at 60 km/h and counts 3 seconds. During the countdown the autopilot drives, with the throttle almost closed. When GO appears the car is at about 59 km/h and the turbo is empty. Only a level 9 engine already has some pressure, thanks to anti-lag: about 0.15 bar on the Skyline GT-R, and more on cars that reach GO at higher rpm.

**There is a push for those who press the throttle at the right time.** If you *start* to accelerate in the first 0.2 seconds after GO, you get 5.4 km/h at once and 1,000 CP. What counts is the moment the throttle leaves zero. If you were already holding it during the countdown you get nothing: let go, and press again at GO. Some rivals know how to do it too.

## Nitro

Nitro multiplies torque by 1.5 while it is open. The three bottles last 15, 30 and 45 seconds, and weigh 10, 15 and 20 kg. It does not count for the Speed Metric.

## Heat

Higher engine levels heat oil and water more, and the intake cools them back. Driving close in someone's slipstream cuts the air to the radiator in half. When a warning light comes on, the engine goes into a protection mode: torque and the rev limit fall to 70%, and the maximum turbo pressure is cut in half.

## Formulas and code analysis

The engine curve is built in `BPFL_SelectedCar::Compute Engine Tune`. While driving, `UPowerUnit::Update` does the math, and the turbo gets its values in `SetTurboParameter`.

### Maximum pressure and torque

```math
B = \frac{T_{max}}{9 \cdot V} - 1
```

`B` is the maximum pressure in bar, `T_max` the maximum torque in kgf·m and `V` the displacement in liters. In rotary engines the displacement counts 1.5 times. The game has a table with the pressure of each engine (`MaxBoostNum`) but does not use it: this formula is what counts.

The torque with the pressure `p` of each moment:

```math
T = T_{full} \cdot \left[\,e + (1 - e) \cdot (1 + p) \cdot e\,\right] \qquad e = \frac{1}{1 + B}
```

`T_full` is the torque of the full curve. With the turbine empty, the stock BNR34 makes 82% of it, and with every part at its best, 65%.

### The turbine

```math
\frac{d\omega}{dt} = \frac{D - k_d \cdot \omega}{0.02}
```

```math
D = \frac{n_s \cdot a \cdot (4 - w) \cdot s}{8} \qquad n_s = \max\left(7000 \cdot \frac{n}{n_{max}},\ 1000\right) \qquad s = \max\left(\sqrt{b_{in} \cdot b_{ex}},\ 1\right)
```

```math
p = \min\left(1.5 \cdot 10^{-10} \cdot \omega^2 \cdot a - 0.8 \cdot (1 - a),\ B\right)
```

- **ω** is the turbine speed, **a** the throttle (0 to 1), **n** the engine speed.
- **w** is the wastegate. It opens by 1 per second, up to 4, while the pressure is over the maximum, and closes by 2 per second when it is under.
- **k_d** is the drag of the turbine, by engine level.
- **s** comes from the filling values of the intake and the exhaust.

| Engine level | 0–4 | 5–6 | 7–9 |
| :--- | :-: | :-: | :-: |
| Turbine drag | 0.030 | 0.025 | 0.020 |

The anti-lag of engine 9 replaces the push with this one, with the throttle below 10%:

```math
D = 0.2 \cdot n_s \qquad (a < 0.1,\ \ n_s > 1500)
```

### Intake and exhaust

The first value counts when the engine level is in the matching range. The second one, outside it.

| Exhaust | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Torque, matched | 1.00 | 1.02 | 1.04 | 1.06 | 1.08 | 1.10 | 1.15 |
| Torque, not matched | 1.000 | 1.014 | 1.028 | 1.050 | 1.070 | 1.090 | 1.120 |
| Turbo filling | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 | 1.6 |
| Matches engine | – | 0–2 | 3–4 | 5–6 | 6–7 | 8–9 | 8–9 |

| Intake | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Torque, matched | 1.000 | 1.015 | 1.030 | 1.045 | 1.060 | 1.080 | 1.125 |
| Torque, not matched | 1.0000 | 1.0105 | 1.0210 | 1.0350 | 1.0500 | 1.0700 | 1.0900 |
| Turbo filling | 1.00 | 1.04 | 1.08 | 1.12 | 1.16 | 1.20 | 1.25 |
| Matches engine | – | 0–2 | 2–3 | 4–5 | 6–7 | 8–9 | 8–9 |

Outside the range, the filling falls in the same proportion as the torque.

### Power

```math
P = \frac{T \cdot n}{716.2}
```

With T in kgf·m and n in rpm, the result is in PS.

### Heat

```math
q = 1 + c_{engine} - c_{intake}
```

`q` multiplies the heat the engine puts into the water and the oil.

| Engine level | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Heats | 0 | 0.05 | 0.10 | 0.15 | 0.20 | 0.25 | 0.30 | 0.35 | 0.40 | 0.50 |

| Intake level | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Cools | 0 | 0.20 | 0.25 | 0.35 | 0.45 | 0.55 | 0.60 |

There are 6.5 kg of water and 4 kg of oil. The cooling air grows with speed only up to 50 m/s (180 km/h). The temperature steps are 90, 100, 110 and 120 °C for the water. For the oil they are 110, 120 and 130 °C without a turbo, and 115, 125 and 135 °C with one.

### Start and nitro

- The push is given when the throttle leaves zero with the battle time between 0 and 0.2 s: +150 cm/s for the car and +1,000 CP.
- Nitro uses 1,000 units per second, from bottles of 15,000, 30,000 and 45,000.
- In protection mode (`bSafeMode`), torque × 0.7, rev limit × 0.7 and maximum pressure × 0.5.

### What the analysis showed

- **The calculated turbo matches the game's.** On a BNR34 with engine 9, the game showed 0.31 bar 0.16 s after GO. The math gives 0.30, with nothing adjusted.
- **The square root matters.** With the best exhaust and intake, the filling value is 1.6 × 1.25 = 2, but the turbine only gets √2, or 41% more push.
- **Wastegate, brakes and nitro do not change the mix of the curves.** Only the pressure does.

---

[Contents](README.md) · Previous: [Speed Metric](speed-metric.md) · Next: [Grip](grip.md)

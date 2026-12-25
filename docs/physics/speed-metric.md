# Speed Metric

[Contents](README.md) · Next: [Engine, turbo and nitro](engine-and-turbo.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

The Speed Metric is top speed plus a prize for getting to 150 km/h quickly:

> **Speed Metric = top speed (km/h) + 1000 ÷ time from 0 to 150 km/h (s)**, cut to two decimals

A car that reaches 260 km/h and takes 12.9 s to get to 150 scores 260 + 77 = 337. With every part at its best the same car does 363 km/h and 4.6 s: 363 + 218 = 581.

![Acceleration of the Skyline GT-R with stock parts and with the best parts](../img/speed-metric.en.svg)

The prize grows fast when the time is already short. Going from 13 s to 12 s is worth 6 points; from 5 s to 4 s, 50.

## The run behind the number

The game does not use a table. It drives the car in a straight line on paper, 60 steps per second:

1. **Push.** Engine torque × gear × final gear ÷ tire radius.
2. **Drag.** `0.645 × Cd × frontal area × (speed − 1)²`, with speed in m/s.
3. **Rolling.** Proportional to weight. Better tires roll more freely: the coefficient falls from 10 to 6.5.
4. **Speed.** What is left of the push, divided by the weight of the car plus 100 kg for the driver.
5. **Shift.** 200 rpm before the red line. During the shift there is no push.

![Push and drag as speed rises: where they meet is the top speed](../img/drag.en.svg)

## What this run leaves out

It assumes perfect grip, turbo already full and no nitro. So the Speed Metric **says nothing about**:

- grip, tires that wear, suspension, brakes, differential
- wheelspin, even when a very short 1st gear would only burn rubber
- how long the turbo takes to fill
- nitro

Two cars with the same number can be very different to drive. A setup made only to raise the number is often worse on the road, which is why the program also has a [balanced search](optimizer.md).

## What moves it most

| Part | From original to best |
| :--- | :--- |
| Engine, intake, exhaust | more torque; intake and exhaust work best when their level matches the engine's |
| Gearbox and clutch | each shift falls from 1.4 s to 0.3 s, plus 5% torque at the wheels |
| Body | 25% less drag, up to 15% less weight, plus 5% torque at the wheels |
| Tires | less rolling resistance (grip does not count here) |
| Gears | free, and worth dozens of points |

## Formulas and code analysis

The game works this out in `BPFL_VehicleCalculation::ComputeSpeedMetricScoreFromVehicle`, from the car's data, its parts and its gears. Nothing else goes in.

### The number

```math
\text{Speed Metric} = v_{max} + \frac{1000}{\max(t_{150},\ 1)}
```

`v_max` is in km/h and `t_150` in seconds. The result is cut, not rounded, at the second decimal.

### One step of the run

The game repeats this every 1/60 of a second, starting from a standstill:

```math
F_{push} = \frac{T \cdot i_g \cdot i_f}{r}
```

```math
F_{drag} = 0.645 \cdot C_d \cdot A \cdot (v - 1)^2
```

```math
F_{roll} = m \cdot \min\left(9.8 \cdot (v - 1),\ 0.0098 \cdot c_{rr}\right)
```

```math
a = \frac{F_{push} - F_{drag} - F_{roll}}{m} \qquad v \leftarrow v + a \cdot \Delta t
```

```math
n = 9.5493 \cdot \frac{v}{r} \cdot i_g \cdot i_f
```

- **T** is the torque at the wheels in N·m, `i_g` the gear and `i_f` the final gear.
- **0.645** is half of the air density the game uses, 1.29 kg/m³.
- **A** is the frontal area: width × (height − ground clearance).
- **m** is the weight of the car plus 100 kg.
- **c_rr** is the average rolling coefficient of the front and rear tires.
- **n** is the engine speed. It never goes below 793 rpm.

A gear ends 200 rpm before the rev limit, or when the acceleration falls below 0.01 m/s². The top speed is the highest the car reaches.

The radius **r** is that of the rear tire, in meters, with width L in mm, profile P in % and rim R in inches:

```math
r = \frac{1}{100} \cdot \left(\frac{L \cdot P}{1000} + \frac{2.54 \cdot R}{2}\right)
```

### Torque at the wheels

```math
T = 9.8 \cdot T_{max} \cdot c(n) \cdot k_{in} \cdot k_{ex} \cdot \eta_{gear} \cdot \eta_{body}
```

`T_max` is the engine's maximum torque in kgf·m, `c(n)` is its curve (one point every 400 rpm), and the four factors come from the intake, the exhaust, the gearbox and the body.

### Shifts

```math
t_{shift} = \frac{4 \cdot (t_{gear} + 0.05)}{k_{clutch}}
```

### The values of each part

| Level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Gearbox time (s) | 0.30 | 0.26 | 0.22 | 0.18 | 0.14 | 0.10 |
| Clutch force | 1.0 | 1.2 | 1.4 | 1.6 | 1.8 | 2.0 |
| Whole shift (s) | 1.40 | 1.03 | 0.77 | 0.57 | 0.42 | 0.30 |
| Gearbox efficiency | 1.00 | 1.01 | 1.02 | 1.03 | 1.04 | 1.05 |
| Body efficiency | 1.00 | 1.01 | 1.02 | 1.03 | 1.04 | 1.05 |
| Drag (× Cd) | 1.00 | 0.95 | 0.90 | 0.85 | 0.80 | 0.75 |
| Tire rolling | 10 | 9 | 8 | 7.5 | 7 | 6.5 |

Intake and exhaust values are in [Engine, turbo and nitro](engine-and-turbo.md#formulas-and-code-analysis).

### Weight

Each part replaces the weight of the original with its own:

| Level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Body, fixed part (kg) | 0 | +3 | +3 | +20 | +20 | +20 |
| Body, share of the car's weight | 0% | 0% | −5% | −5% | −4% | −15% |
| Suspension, share of the car's weight | 2.4% | 2.2% | 2.2% | 2.2% | 2.1% | 2.0% |
| Gearbox (× √original torque) | 15 | 15 | 17 | 17 | 17 | 15 |
| Clutch (× √original torque) | 2.5 | 3.0 | 3.5 | 4.0 | 4.5 | 5.0 |

Engine, exhaust, intake and brakes are weighed by their size: displacement, car length, pipe thickness, disc diameter. The LSD adds a little according to the torque, and nitro adds 10, 15 or 20 kg.

### What the analysis showed

- **The math matches the game's screen.** We rebuilt the whole run outside the game and compared it with 11 readings of the tuning screen, on three cars. All 11 were equal to the second decimal.
- **Body 4 weighs more than body 3.** Both add 20 kg, but level 3 takes 5% off the weight and level 4 takes 4%. Level 4 still wins on drag and efficiency.
- **Only shifting costs dead time.** Grip, turbo and nitro do not appear anywhere in the function.

---

[Contents](README.md) · Next: [Engine, turbo and nitro](engine-and-turbo.md)

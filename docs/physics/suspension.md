# Suspension and alignment

[Contents](README.md) · Previous: [Grip](grip.md) · Next: [Brakes, differential and air](brakes-differential-aero.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

The suspension decides how the weight is shared between the four tires at each moment. It adds no grip by itself: it keeps the tires pressed evenly.

## Springs

The game starts from the weight each wheel carries and how far the suspension can travel, and works out a spring that fits that car. The menu, from −5 to +5, moves between a softer and a stiffer version of it, with 0 as the car's own. So **+2 is not the same spring in two cars**. A better suspension part makes the whole range stiffer.

At the end of the travel there is a rubber stop, sized to hold 4.5 times the weight.

## Dampers

Their base is the *critical damping*, the exact value where the car settles without bouncing: `2 × √(spring × mass)`. Stiffer springs raise it on their own. The menu, from −15 to +15, goes below and above that base, and **balance** divides the result: 50 is even, more than 50 brakes the extension more, less than 50 brakes the compression more.

## Anti-roll bars

The game calls them *stabilizers*. They only act when the left and right wheels are at different heights, that is, in corners. From −5 to +5 the force goes from 1 to 3 times the bar's base, which follows the spring of that axle: a stiffer spring also makes a stiffer bar.

Here the game differs from a real car. The bar holds the body, but it does not move weight from one tire to the other. So making an axle stiffer does **not** make that axle lose grip first.

What changes is how the car reacts when you brake in the middle of a corner. In our simulator, the Skyline GT-R (BNR34) with the best parts and everything at 0 tightens the corner by about 14% under braking. With the bars at −5 it is 9%, and at +5 it is 17%.

## Ride height

−5 to +5 in the menu. How far it goes depends on the car, since each one has its own limits.

## Camber

It is not just looks. A leaned tire pulls sideways with a force of `weight × angle ÷ 40°`, on top of the slip angle: 4° gives a tenth of the weight. Each menu point is worth 1°, in any car.

**Negative camber is not always better.** In this game it pushes each wheel away from the car, and the outer tire, which does most of the work, loses cornering force.

But in many cars the suspension itself leans the wheel as it compresses, by 2° to 4° even with the car standing still, and toward the positive side. In those, a little negative at the front corrects the excess. In our simulator the best front value came out like this:

| Front suspension | Best camber on the C1 | Examples |
| :--- | :---: | :--- |
| Leans the wheel as it compresses | −2 to −3 | AE86, 86, Vitz, WRX STI |
| Does not lean it | 0 to +2 | Skyline GT-R (BNR34), RX-7 (FD3S) |

Going far beyond that is expensive: ±10 in the menu made two C1 laps 2 to 14 seconds slower. At the rear, camber hardly changes the time.

## Toe

It really turns the wheel, one degree per menu step, and the tire then works at an angle all the time. In our simulator we tried ±1 on each axle of all 164 cars. The car was almost always slower, by up to 5 seconds over two C1 laps. A few gained time, such as the R35 with −1 at the rear, and 0.25 seconds at most. **Leave it at 0.**

## The car has help

Two systems you do not see in the menu keep the car on its wheels: a force that pushes the body back when it leans too much, and a damping of the car's rotation that is strongest with the wheel straight and goes away as you steer. That is part of why cars feel so stable at 300 km/h.

## Formulas and code analysis

The springs and dampers of each car are worked out in `BPFL_SelectedCar::Compute Suspension Tune` and `ComputeSuspensionBaseSpec`. The menu is applied in `BP_GameVehicle::RefrectionSettingInfo`.

### Spring

```math
c = 3.0 + c_{part} + \frac{menu}{5}
```

```math
k = \frac{0.5 \cdot 9.8 \cdot c \cdot m_{wheel}}{0.10}
```

`m_wheel` is the mass the wheel carries, and 0.10 m is the compression travel, the same in every car. The value `c_part` comes from the part:

| Suspension level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| c_part | 0.0 | 0.4 | 0.8 | 1.2 | 1.6 | 2.0 |
| c at menu −5 / 0 / +5 | 2.0 / 3.0 / 4.0 | 2.4 / 3.4 / 4.4 | 2.8 / 3.8 / 4.8 | 3.2 / 4.2 / 5.2 | 3.6 / 4.6 / 5.6 | 4.0 / 5.0 / 6.0 |

With the car standing still the spring sinks `20 ÷ c` centimeters: 6.7 cm with the original and 4 cm with the best.

The rubber stop comes in at 7 cm of travel:

```math
k_{stop} = \frac{4.5 \cdot 9.8 \cdot m_{wheel}}{L_{stop}}
```

### Damper

```math
C_{crit} = 2 \cdot \sqrt{k \cdot m_{wheel}}
```

The game works out three values of `C`, each with the spring of the same point, and joins them with straight lines:

| Menu | −15 | 0 | +15 |
| :--- | :-: | :-: | :-: |
| Share of the critical damping | 0.7 | 1.0 | 1.3 |

The balance `b` (0 to 1) divides the result between extension and compression:

```math
C_{rebound} = 2 \cdot C \cdot b \qquad C_{bump} = 2 \cdot C \cdot (1 - b)
```

The force, with the speed `v` of the rod in m/s, limited to 0.6:

```math
F = 1.5 \cdot C \cdot v \quad (v \leq 0.1) \qquad F = 0.15 \cdot C + 0.75 \cdot C \cdot (v - 0.1) \quad (v > 0.1)
```

### Anti-roll bar

```math
F_{bar} = 0.5 \cdot k_{bar} \cdot (s_{left} - s_{right}) \qquad k_{bar} = 0.25 \cdot k_{0} \cdot j
```

`k₀` is the spring of that axle with the menu at 0, `s` is the travel on each side, and `j` goes from 1 (menu −5) to 3 (menu +5). `Apply Anti Roll Bar` applies this force to the body only.

### Camber and toe

Each menu point is worth **1°** in both, in any car: camber goes up to 10° and toe up to 5°.

```math
F_{camber} = N \cdot \min\left(\frac{|\gamma|}{40^\circ},\ 1\right)
```

The camber force comes in before the tire's sideways limit: it can take force away at the peak, but not go past it.

In some types of suspension the travel `s` also leans the wheel, according to the length of the arm:

```math
\gamma_{dyn} = 0.5 \cdot 57.3 \cdot \frac{s}{L_{arm}}
```

Toe has no formula of its own. It turns the wheel, and the force shows up in the [slip angle](grip.md#slip-angle).

### Steering

The wheel turns less as speed rises. With `v` in m/s, from 8 m/s (29 km/h) up:

```math
\delta_{max} = \max\left(\delta_{car} \cdot \frac{15}{(v - 8) + 15},\ 10^\circ\right)
```

If the car slides, the limit for countersteering grows up to the angle of the slide. The inner wheel turns more than the outer one, with W the distance between the front wheels and L the wheelbase:

```math
\delta_{in} = \arctan\left(\frac{1}{\cot\delta_{out} - W / L}\right)
```

### The help

`AngularDampingControll` holds back the rotation of the car, more so with the wheel straight:

```math
D_{yaw} = D_0 \cdot (1 - |steer|)
```

`RollSuppression` and `ForceRollSuppresion` push the body back when it leans or pitches past a limit.

### What the analysis showed

- **A damper at 0 is already the exact critical damping**, at every part level. In our simulator, changing it hardly moves the time.
- **The bar does not move weight between the tires.** The weight on a tire comes only from the spring.
- **The rear spring is worked out with the front coefficient.** It is a slip in the code, with no effect today because no car has different values for the two.
- **Camber works the other way around from a real car.** Negative, it pushes the wheel away from the car.

---

[Contents](README.md) · Previous: [Grip](grip.md) · Next: [Brakes, differential and air](brakes-differential-aero.md)

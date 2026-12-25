# Brakes, differential and air

[Contents](README.md) · Previous: [Suspension and alignment](suspension.md) · Next: [Traffic](traffic.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

## Brakes

Each brake level has a target: the distance to stop from 100 km/h.

| Level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Meters | 35 | 33 | 31 | 29 | 27 | 25 |

The game works out the force for that, `mass × speed² ÷ (2 × distance)`, and sends **80 to 87% of it to the front**, depending on the car. It is still the tire that stops the car: a force above the [grip](grip.md) only locks the wheel.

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
- **Slipstream** cuts up to 70% of the drag, and takes the downforce with it: be careful in fast corners right behind someone. The effect is full up to a third of a second from the car ahead and ends at 1 second.

## Formulas and code analysis

### Brakes

`BPFL_SelectedCar::ComputeBrakeTune` works out the mass each axle has to stop, and `BPFL_Utility::Compute Stop Force` turns it into force:

```math
F_{stop} = m \cdot \frac{v^2}{2 \cdot \max(d,\ 1)}
```

`v` is 27.78 m/s (100 km/h) and `d` the distance in the table at the top. The masses for each wheel, with `m_F` and `m_R` the original weight of each axle:

```math
m_{off} = 0.65 \cdot \frac{m_R + 100}{2}
```

```math
m_{front} = \frac{m_F + 100}{2} + m_{off} \qquad m_{rear} = \frac{m_R + 100}{2} - m_{off}
```

0.65 is the `BrakeForceFrontCoef` of every car. The balance in the menu multiplies the force of the axle:

```math
k_{balance} = 0.6 + 0.4 \cdot \frac{menu + 10}{10}
```

With ABS on, above 2 m/s:

```math
F_{brake} \leq 0.8 \cdot F_{max}
```

The handbrake acts only on the rear wheels, each one with the force to stop half of the car.

### Disc temperature

```math
\Delta T = \frac{E}{C} - \left(T^4 - T_{air}\right) \cdot k \cdot \max(v,\ 1) \cdot \Delta t
```

`E` is the energy of the braking and `C` how much heat the disc holds. The temperature stops at 800 °C, or 1,000 °C at level 5.

### Differential

`UDifferential::Update` looks for this lock, with `a` the throttle:

```math
L_{target} = L_0 + a \cdot (L_{max} - L_0) \qquad L_0 = \frac{initial}{20} \cdot L_{max} \qquad L_{max} = \frac{ratio}{10}
```

| Type | 1 way | 1.5 way | 2 way |
| :--- | :-: | :-: | :-: |
| On the throttle | the formula above | the formula above | the formula above |
| Off the throttle | 0 | half of L_max | L_max |

The current lock moves toward it little by little:

```math
L \leftarrow L + \frac{\Delta t}{t_{react}} \cdot (L_{target} - L)
```

| LSD level | 0 | 1 | 2 | 3 |
| :--- | :-: | :-: | :-: | :-: |
| Reaction time (s) | 0.50 | 0.50 | 0.25 | 0.10 |
| Lock multiplier | 1.0 | 1.0 | 1.0 | 1.0 |

Both wheels get all they can take when

```math
L \cdot (T_{left} + T_{right}) \geq |T_{left} - T_{right}|
```

and, if not, the one with more grip is limited to

```math
T_{high} = T_{low} \cdot \frac{1 + L}{1 - L}
```

### Air

```math
F_{drag} = 0.645 \cdot C_d \cdot k_{body} \cdot A \cdot (v - 1)^2 \cdot k_{tow}
```

```math
F_{down} = -0.645 \cdot (C_{l,car} + C_{l,body}) \cdot 0.3 \cdot W \cdot L \cdot (v - 1)^2 \cdot k_{tow}
```

W and L are the width and length of the car. `C_l,car` is 0.008 in all of them.

| Body | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Drag (k_body) | 1.00 | 0.95 | 0.90 | 0.85 | 0.80 | 0.75 |
| Downforce (C_l,body) | 0 | 0 | 0 | −0.1 | −0.2 | −0.5 |

On the BNR34 with body 5, at 300 km/h, that is about 540 kg more on the tires.

### Slipstream

`BP_GameVehicle::GetToeEffectCoef` measures the distance to each car ahead and keeps the strongest effect. `ToeComponent::ComputeCoef` gives the value, with `d` in meters and `v` your speed in m/s, up to 100:

```math
e = \min\left(1.02 \cdot \left[1 - \left(\frac{d}{v}\right)^4\right],\ 1\right) \qquad k_{tow} = 0.92 - 0.62 \cdot e
```

Distance divided by speed is the time between the two cars. So the slipstream reaches **1 second**:

| Time to the car ahead | up to 0.37 s | 0.5 s | 0.75 s | 0.9 s | 1 s |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Less drag and downforce | 70% | 67% | 51% | 30% | 8% |

At 300 km/h, 0.37 seconds is 31 meters. That is also the only range where the air to the radiator is cut in half.

### What the analysis showed

- **The front brakes do 80 to 87% of the work**, depending on the car, far more than the share of weight there. So in hard braking it is the front tires that reach their limit.
- **The discs cool by the wrong math.** The physical law asks for the air temperature to the fourth power, and the game forgot the power.
- **The disc temperature never comes back to the brake force.** Only the glow and the sound read it.
- **The lock multiplier exists and is 1 at every level.** Another column of the table goes from 0.2 to 1.0, but it is not the one used here.
- **The slipstream is strong**: 70% less drag, against 25% from the best body.

---

[Contents](README.md) · Previous: [Suspension and alignment](suspension.md) · Next: [Traffic](traffic.md)

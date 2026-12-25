# Grip

[Contents](README.md) · Previous: [Engine, turbo and nitro](engine-and-turbo.md) · Next: [Suspension and alignment](suspension.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

A tire can push with a force up to

> **limit = weight on the tire × grip**

and the grip for driving is three numbers multiplied:

| Number | Values |
| :--- | :--- |
| The car | 1.45 in 162 of the 164 cars; two opponents' cars have less on one axle (1.35 and 1.25) |
| Tire level | 1.0, 1.2, 1.4, 1.6, 1.8, 2.0 |
| Compound | Hard 1.0, Medium 1.1, Soft 1.2 |

Sideways, the car's own value varies a lot more, usually higher at the rear, and the tire level goes from 1.0 to 1.5. **The compound barely changes cornering grip**: what Soft really helps with is putting power down. The game uses one compound for all four wheels. Tire width does not change driving grip.

## Weight moves

Under acceleration weight shifts to the rear: `shift = mass × acceleration × height of the center of gravity ÷ wheelbase`. That helps a rear-wheel drive car start and hurts a front-wheel drive one.

## One budget for two jobs

What a tire spends pushing forward it cannot spend holding the corner:

![Friction ellipse: the more force used to drive, the less is left to corner](../img/friction-ellipse.en.svg)

Using half of the driving limit still leaves 87% for the corner. Using 90% leaves 44%. **If the wheel spins, the corner gets zero.** That is why a rear-wheel drive car goes sideways at once when you press the throttle too hard.

## Slip angle

To make a cornering force the tire has to point a little away from where it is going. The force grows up to 20°, quickly at first: 58% at 5° and 88% at 10°. Past the peak it falls slowly, so slides are easy to hold.

![Cornering force by slip angle](../img/slip-angle.en.svg)

## Wear

Each compound keeps its grip up to half of its life. From there it falls in a straight line to 0.6.

![Grip of each compound as the tire wears](../img/tyre-wear.en.svg)

Life is 80 for Soft, 140 for Medium and 200 for Hard, in the game's unit. For every meter, each tire loses:

> **wear = 0.003 × (weight on the tire ÷ weight standing still) × (1 + share of the driving grip used) × (1 + sideways sliding) × (1 + wheelspin)**

What counts is the distance; speed is not in the formula. But at high speed the driven tire works close to its limit, and that can almost double the loss.

**When it wears** depends on the game's option that shows oil and water temperature:

- **On:** tires always wear, outside battles too, at half this rate.
- **Off:** they only wear in battles, at the full rate.

## TCS

- **On:** when the push goes over the limit, the wheel still delivers the limit. If two or more wheels are spinning the throttle is also cut, and comes back in half a second.
- **Off:** while the push is over the limit, that wheel delivers **nothing**, forward or sideways.

So with a strong car TCS on is faster unless your right foot is very good. Only the ON/OFF switch counts; see [what does nothing](what-does-nothing.md).

## All-wheel drive

The torque split is the share that goes to the **rear**: the menu's 80:20 is 80% front, 20% rear. That is only the starting point, because the center differential moves it. There are four kinds:

- **ATTESA (GT-R):** sends torque to the front when the rear gets near its limit, up to half.
- **DCCD (WRX STI):** moves toward 50:50 as you accelerate in a straight line.
- **ACD (Lancer Evolution):** always starts from 50:50, and **the split in the menu does not count**. It locks as you accelerate in a straight line, opens as you turn the wheel, and locks again when you countersteer. The handbrake opens it completely.
- **Ordinary (all other AWD cars):** starts from the split in the menu and sends more torque to the axle with more grip, as far as the center LSD allows.

The split changes three things at once. More torque at the rear makes the car a little faster on the C1, makes it tighten the corner more when you brake, and wears the rear tires more. Near 50:50 the four tires wear evenly and last longer. In our simulator the best balance was mostly between 70% and 80% to the rear on the C1, and 50% on the Wangan. With the best parts, more than half of the cars ended up with 100% to the rear on the C1. We suggest no value for cars with DCCD or ACD, because the car itself decides the split.

## Formulas and code analysis

The force of each tire comes from `UTireModelComponent::UpdateParameter`, and the weight on it from `USusModelComponent::Update`.

### The driving limit

```math
F_{max} = N \cdot \mu_{car} \cdot k_{level} \cdot k_{compound}
```

```math
N = 9.8 \cdot (n \cdot m_s + m_w) \qquad 0 \leq n \leq 3
```

`n` is how hard the spring pushes compared with the car standing still: it never goes over 3. `m_s` is the mass resting on the wheel and `m_w` that of the wheel and tire.

| Tire level | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Driving | 1.0 | 1.2 | 1.4 | 1.6 | 1.8 | 2.0 |
| Sideways | 1.0 | 1.1 | 1.2 | 1.3 | 1.4 | 1.5 |

### Weight that moves

```math
\Delta N = \frac{m \cdot a \cdot h}{L}
```

```math
h = 0.5 \cdot h_{car} \cdot \left(1 - \frac{c_{body}}{100}\right) \qquad w_f = 0.5 + 0.5 \cdot (w_{f,car} - 0.5)
```

The game uses **half** of the center of gravity height in the car's sheet, and also half of the imbalance between the axles: a car with 60% of its weight at the front behaves like one with 55%. The body part also lowers the height by 3, 3, 4, 4 and 10%, from level 1 to 5.

### Sideways force

```math
f(\alpha) = 1 - \left(1 - \frac{\alpha}{20}\right)^3 \qquad (\alpha < 20^\circ)
```

```math
f(\alpha) = 1 - \left(\frac{\alpha - 20}{160}\right)^2 \qquad (\alpha \geq 20^\circ)
```

```math
F_y = f(\alpha) \cdot \mu_{side} \cdot N \cdot \min\left(\frac{v}{10},\ 1\right)
```

```math
\mu_{side} = \mu_{side,car} \cdot k_{side} \cdot k_{axle}
```

- **α** is the slip angle in degrees, and the speed **v** is in m/s: below 36 km/h the force gets smaller.
- **The car's μ** goes from 0.72 to 1.29 at the front and from 0.80 to 1.54 at the rear.
- **k_axle** is 1.0 at the front and **1.4 at the rear**, in every car.

What was already spent on driving lowers the maximum:

```math
F_{y,max} = \mu_{side} \cdot N \cdot \sqrt{1 - \left(\frac{F_x}{F_{max}}\right)^2}
```

On top of that comes a resistance to dragging the tire sideways, the only part where the compound counts: `k_res` is 1.0 for Soft, 0.9 for Medium and 0.8 for Hard.

```math
F_{res} = k_{res} \cdot N \cdot \sin\alpha
```

### Wear

For every meter driven:

```math
\Delta_{life} = 0.003 \cdot k \cdot \frac{N}{N_0} \cdot \left(1 + \frac{|F_x|}{F_{max}}\right) \cdot (1 + |\sin\alpha|) \cdot (1 + |s|)
```

`N/N₀` is the weight on the tire divided by the weight standing still, and `s` the wheelspin. `k` is 0.5 with the temperature option on, and 1 with it off, in battle. Past half of its life the grip falls like this:

```math
g = 0.6 + (g_{new} - 0.6) \cdot \frac{life}{life_{max} / 2} \qquad \left(life < \frac{life_{max}}{2}\right)
```

| Compound | Soft | Medium | Hard |
| :--- | :-: | :-: | :-: |
| New grip | 1.2 | 1.1 | 1.0 |
| Life | 80 | 140 | 200 |
| Starts to fall at | 40 | 70 | 100 |

### TCS

When two or more driven wheels spin, `ComputeAcceleFromTRC` cuts the throttle `a` to

```math
a_{cut} = 0.5 \cdot a \cdot \frac{F_{max}}{F_{requested}}
```

and gives it back in a straight line over 0.5 s. The ON/OFF switch also decides what a spinning wheel delivers: `F_max` when on, zero when off.

### All-wheel drive

`BP_GameVehicle::ApplyLsdCenter` works out the share of torque that goes to the **front**.

**ATTESA**, when the rear goes over 50% of its limit (if it spins, straight to 0.5):

```math
x_{front} = \frac{F_{rear} - 0.5 \cdot F_{max,rear}}{F_{rear}}
```

**DCCD**, in a straight line, with `x₀` from the menu and `a` the throttle:

```math
x_{front} = x_0 + (0.5 - x_0) \cdot a
```

In both, at every step the game moves 30% of the way to the calculated value.

**ACD**: starts from 0.5 and only the lock changes. It equals the throttle in a straight line, falls to `1 − steering` as you turn, rises with `steering` as you countersteer, and is zero with the handbrake.

### What the analysis showed

- **The front axle is almost always the limit.** Because of the 1.4 at the rear, the car tends to understeer as long as the rear wheels do not spin.
- **We repeated the tire math 400 times with the game's own code**, with random angles, weights, speeds and cambers, to check the formulas above.
- **Driving grip is 1.45 in 162 of the 164 cars.** What sets cars apart in corners is their sideways grip, their weight and where it sits.

---

[Contents](README.md) · Previous: [Engine, turbo and nitro](engine-and-turbo.md) · Next: [Suspension and alignment](suspension.md)

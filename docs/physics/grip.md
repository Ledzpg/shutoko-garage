# Grip

[Contents](README.md) · Previous: [Engine, turbo and nitro](engine-and-turbo.md) · Next: [Suspension and alignment](suspension.md)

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

The split changes three things at once. More torque at the rear makes the car a little faster on the C1, makes it tighten the corner more when you brake, and wears the rear tires more. Near 50:50 the four tires wear evenly and last longer. In our simulator the best balance was around 60% to the rear on the C1 and 50% on the Wangan. We suggest no value for cars with DCCD or ACD, because the car itself decides the split.

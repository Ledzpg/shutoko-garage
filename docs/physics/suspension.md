# Suspension and alignment

[Contents](README.md) · Previous: [Grip](grip.md) · Next: [Brakes, differential and air](brakes-differential-aero.md)

The suspension decides how the weight is shared between the four tires at each moment. It adds no grip by itself: it keeps the tires pressed evenly.

## Springs

The game starts from the weight each wheel carries and how far the suspension can travel, and works out a spring that fits that car. The menu, from −5 to +5, moves between a softer and a stiffer version of it, with 0 as the car's own. So **+2 is not the same spring in two cars**. A better suspension part makes the whole range stiffer.

At the end of the travel there is a rubber stop, sized to hold 4.5 times the weight.

## Dampers

Their base is the *critical damping*, the exact value where the car settles without bouncing: `2 × √(spring × mass)`. Stiffer springs raise it on their own. The menu, from −15 to +15, goes below and above that base, and **balance** divides the result: 50 is even, more than 50 brakes the extension more, less than 50 brakes the compression more.

## Anti-roll bars

The game calls them *stabilizers*. They only act when the left and right wheels are at different heights, that is, in corners. From −5 to +5 the force goes from 1 to 3 times the bar's base, which follows the spring of that axle: a stiffer spring also makes a stiffer bar.

Here the game differs from a real car. The bar holds the body, but it does not move weight from one tire to the other. So making an axle stiffer does **not** make that axle lose grip first.

What changes is how the car reacts when you brake in the middle of a corner. In our simulator, the Skyline GT-R (BNR34) with everything at 0 tightens the corner by about 15% under braking. With the bars at −5 it is 10%, and at +5 it is 19%.

## Ride height

−5 to +5 in the menu. How far it goes depends on the car, since each one has its own limits.

## Camber

It is not just looks. A leaned tire pulls sideways with a force of `weight × angle ÷ 40°`, on top of the slip angle: 4° gives a tenth of the weight. The same menu value gives different angles in different cars, because each has its own maximum.

**Negative camber is not always better.** In this game it pushes each wheel away from the car, and the outer tire, which does most of the work, loses cornering force.

But in many cars the suspension itself leans the wheel as it compresses, by 2° to 4° even with the car standing still, and toward the positive side. In those, a little negative at the front corrects the excess. In our simulator the best front value came out like this:

| Front suspension | Best camber on the C1 | Examples |
| :--- | :---: | :--- |
| Leans the wheel as it compresses | −2 to −3 | AE86, 86, Vitz, WRX STI |
| Does not lean it | 0 to +2 | Skyline GT-R (BNR34), RX-7 (FD3S) |

Going far beyond that is expensive: ±10 in the menu made two C1 laps 3 to 15 seconds slower. At the rear, camber hardly changes the time.

## Toe

It really turns the wheel, one degree per menu step, and the tire then works at an angle all the time. In our simulator we tried ±1 on each axle of all 164 cars. The car was almost always slower, by up to 5 seconds over two C1 laps, and dodging hardly improved. The exception was −1 at the rear on a few cars, such as the R35 and the LFA: they gained 0.2 seconds at most. **Leave it at 0.**

## The car has help

Two systems you do not see in the menu keep the car on its wheels: a force that pushes the body back when it leans too much, and a damping of the car's rotation that is strongest with the wheel straight and goes away as you steer. That is part of why cars feel so stable at 300 km/h.

# Suspension and alignment

[Contents](README.md) · Previous: [Grip](grip.md) · Next: [Brakes, differential and air](brakes-differential-aero.md)

The suspension decides how the weight is shared between the four tires at each moment. It adds no grip by itself: it keeps the tires pressed evenly.

## Springs

The game starts from the weight each wheel carries and how far the suspension can travel, and works out a spring that fits that car. The menu, from −5 to +5, moves between a softer and a stiffer version of it, with 0 as the car's own. So **+2 is not the same spring in two cars**. A better suspension part makes the whole range stiffer.

At the end of the travel there is a rubber stop, sized to hold 4.5 times the weight.

## Dampers

Their base is the *critical damping*, the exact value where the car settles without bouncing: `2 × √(spring × mass)`. Stiffer springs raise it on their own. The menu, from −15 to +15, goes below and above that base, and **balance** divides the result: 50 is even, more than 50 brakes the extension more, less than 50 brakes the compression more.

## Stabilizers

They only act when the left and right wheels are at different heights, that is, in corners. From −5 to +5 the force goes from 1 to 3 times the bar's base, which follows the spring of that axle: a stiffer spring also makes a stiffer bar.

The stiffer axle is the one that loses grip first. Stiffer front: more understeer. Stiffer rear: the car turns more.

## Ride height

−5 to +5 in the menu. How far it goes depends on the car, since each one has its own limits.

## Camber

It is not just looks. A leaned tire pulls sideways with a force of `weight × angle ÷ 40°`, on top of the slip angle: 4° gives a tenth of the weight. The same menu value gives different angles in different cars, because each has its own maximum.

## Toe

The wheel turns on screen, and that is what we can confirm. The value also goes into the tire calculation, but that calculation never reads it. We found no direct effect on tire force.

## The car has help

Two systems you do not see in the menu keep the car on its wheels: a force that pushes the body back when it leans too much, and a damping of the car's rotation that is strongest with the wheel straight and goes away as you steer. That is part of why cars feel so stable at 300 km/h.

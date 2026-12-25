# Speed Metric

[Contents](README.md) · Next: [Engine, turbo and nitro](engine-and-turbo.md)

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
| Transmission and clutch | each shift falls from 1.4 s to 0.3 s, plus 5% torque at the wheels |
| Body | 25% less drag, up to 15% less weight, plus 5% torque at the wheels |
| Tires | less rolling resistance (grip does not count here) |
| Gears | free, and worth dozens of points |

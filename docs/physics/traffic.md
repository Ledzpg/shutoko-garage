# Traffic

[Contents](README.md) · Previous: [Brakes, differential and air](brakes-differential-aero.md) · Next: [What does nothing](what-does-nothing.md)

The game's formulas, with function names and the values of each part, are at the end of the page: [Formulas and code analysis](#formulas-and-code-analysis).

The game does not fill the whole road with cars. It keeps only a few around you: it creates some ahead and removes the ones left behind.

## Where they appear

| | Distance from you |
| :--- | :--- |
| Appear | 350 m ahead (490 m on the Wangan and Yokohane) |
| Disappear | 380 m (532 m on the Wangan and Yokohane) |

If you drive slower than the traffic, the cars start behind you instead and overtake you.

## How many there are

The number depends on the place and on the day of the week **in the game**. These are the cars going your way:

| Place | Mon, Wed | Tue, Thu | Fri | Sat, Sun |
| :--- | :---: | :---: | :---: | :---: |
| C1, New Circular Route, Yokohane | 7 | 8 | 10 | 6 |
| Wangan | 9 | 10 | 11 | 8 |
| Links between Wangan and Yokohane | 6 | 6 | 6 | 6 |

There are always 2 in the oncoming lanes. **Friday is the busiest day, and the weekend is the quietest.** One driver skill also takes cars off the road.

Hard difficulty has fewer: 5, 5, 6 and 4 on the C1, the New Circular Route and Yokohane, 4 on the links, and 1 oncoming. The Wangan stays the same.

Most are ordinary cars. There is a limit for each type, usually 1 or 2 sports cars and 1 or 2 trucks. At weekends, on the Wangan and Yokohane, trucks can come in a convoy of 3.

## How far apart

The game spreads the cars like this:

> **distance between cars = 2 × distance at which they appear ÷ how many**

| Place | Mon, Wed | Tue, Thu | Fri | Sat, Sun |
| :--- | :---: | :---: | :---: | :---: |
| C1, New Circular Route | 100 m | 88 m | 70 m | 117 m |
| Wangan | 109 m | 98 m | 89 m | 123 m |
| Yokohane | 140 m | 123 m | 98 m | 163 m |

This is an average. The game turns it into a waiting time before the next car is created, with a minimum of 1 second.

## Speed and lane

They all drive at **60 km/h**. On Hard difficulty, during a battle, the speed is 90 km/h. A car that blocks a rival's way in a battle may speed up by 20 km/h for 10 seconds.

The lane is drawn at random when the car is created, and **the car stays in it**. Traffic cars use the same AI as the rivals but, outside battles, its rule allows only one option: the center of the current lane. If there is a slower car ahead, the car brakes instead of overtaking.

The exception is when the road changes. If its lane ends, the car moves to the nearest one left.

**The horn does not work.** The game has a rule that makes a car move out of the way when someone honks, and the button is in the list of controls. But no part of the game uses that button, so the rule never comes into play.

## Traffic jams

**Traffic jams are turned off.** The game has the stretches and the table ready, but the function that would choose the day's stretches only clears the list. The function that would add a stretch to it exists, and no part of the game calls it.

If they were on, they would work like this: on these stretches the game would switch to another table, with up to **23 cars** going your way. On the Wangan and Yokohane they would also appear from farther away, at 525 m. The distance between them would drop to about 30 m on the C1 and 46 m on the Wangan.

The map has eight of these stretches:

| Place | Length |
| :--- | :--- |
| C1, one each way | 2.1 and 2.2 km |
| New Circular Route | 1.8 km |
| Wangan | 5.7, 5.8 and 8 km |
| Yokohane, one each way | 7.9 and 8 km |

The cars would still drive at 60 km/h; only their number would change.

## How much time you have

Imagine passing a car in the next lane and finding another one in yours. The time to change lanes is the free space divided by the difference in speed:

> **time = (distance between cars − 10 m) ÷ (your speed − 60 km/h)**

The 10 m are the length of two cars.

| Your speed | C1 on Friday (70 m) | Wangan on Friday (89 m) |
| :--- | :---: | :---: |
| 150 km/h | 2.4 s | 3.2 s |
| 200 km/h | 1.5 s | 2.0 s |
| 250 km/h | 1.1 s | 1.5 s |
| 300 km/h | 0.9 s | 1.2 s |

This is why grip matters so much in traffic: **what limits the dodge is the tire and the weight of the car**, far more than the springs or the anti-roll bars. We used these numbers to choose the program's C1 and Wangan settings.

## Formulas and code analysis

Traffic is created by `BP_RaceManager`, with the amounts in the table `DT_OtherCarAreaInfo` (`DT_OtherCarAreaInfo_Hard` on Hard difficulty).

### Distance between cars

```math
d = \frac{2 \cdot D}{n}
```

`D` is the distance where they appear and `n` the number of cars in the table.

### Wait for the next one

`computeOtherCarSpawnTime` turns the distance into time, with the speeds in m/s:

```math
t = \max\left(\frac{d}{v_{you} - v_{traffic}},\ t_{min}\right) \qquad 1 \leq t_{min} \leq 15
```

The speed difference never counts as less than 1 km/h. For oncoming traffic the two speeds are added.

| Constant | Value |
| :--- | :-: |
| Distance where they appear | 350 m, × 1.4 on the Wangan and the Yokohane |
| Distance where they vanish | 380 m, × 1.4 in the same places |
| Speed | 60 km/h; 90 km/h in battle on Hard |

### What the analysis showed

- **They do not change lanes.** Their brain is the one rivals use (`BTService_LaneChange`), but outside battles the table of rules gives a single option, the center of the current lane.
- **Traffic jams are off.** `UpdateCourseTrafficJam` only calls `ClearTrafficJamInfo`. We searched every file of the game for `AddTrafficJamInfo`, and nothing calls it.
- **The horn is off.** `IA_NIG_Horn` appears only in the list of controls, and the condition that would make a car move over (`bRangedHorn`) is never turned on.

---

[Contents](README.md) · Previous: [Brakes, differential and air](brakes-differential-aero.md) · Next: [What does nothing](what-does-nothing.md)

# What does nothing

[Contents](README.md) · Previous: [Traffic](traffic.md) · Next: [How the gear search works](optimizer.md)

Some values are kept in the save, but the game never uses them in the physics.

| Setting | What happens |
| :--- | :--- |
| Traction control strength | Written and never read. Only TCS ON/OFF counts. |
| Downforce value | Ignored. Downforce comes from the Body upgrade. |
| Tire width among the settings | Ignored. It is a second, unused copy: what counts is the size of the tire fitted to the car. |
| Stretched tire ("Tire width" on the alignment screen) | Looks only. On the road the game uses zero in place of this value. |
| Torque split on the Lancer Evolution | Ignored. The ACD always starts from 50:50. |
| Wings, bumpers, skirts | Looks only. |
| Horn | The button exists, and nothing in the game uses it. |
| Hot brakes | They glow and squeal, and do not lose force. |
| AYC and S-AYC | The whole system is in the game's code, but nothing turns it on. The CP9A is marked with AYC and the CZ4A with S-AYC, and the game never reads that mark: their rear axle uses the ordinary LSD. The ACD, the center differential of both, does work. |

## Slips in the game's code

We found these while reading it. They matter little when driving, but explain some odd results.

- **The rear spring reads the front coefficient.** No car today has different values for the two, so nothing changes in practice.
- **Brake discs cool by the wrong formula.** The air temperature is missing a fourth power. It only changes how long they glow.
- **Two-wheel drive cars lose the LSD with initial torque 0**, whatever the ratio is.

# What does nothing

[Contents](README.md) · Previous: [Traffic](traffic.md) · Next: [How the gear search works](optimizer.md)

Some values are kept in the save, but the game never uses them in the physics.

| Setting | What happens |
| :--- | :--- |
| Traction control strength | Written and never read. Only TCS ON/OFF counts. |
| Downforce value | Ignored. Downforce comes from the body part. |
| Tire width as a setup value | Ignored. The width that counts is the one of the wheel itself. |
| Wings, bumpers, skirts | Looks only. |
| Hot brakes | They glow and squeal, and do not lose force. |
| AYC and S-AYC | The whole system is in the game's code, but nothing turns it on. |

## Slips in the game's code

We found these while reading it. They matter little when driving, but explain some odd results.

- **The rear spring reads the front coefficient.** No car today has different values for the two, so nothing changes in practice.
- **Brake discs cool by the wrong formula.** The air temperature is missing a fourth power. It only changes how long they glow.
- **Two-wheel drive cars lose the LSD with initial torque 0**, whatever the ratio is.

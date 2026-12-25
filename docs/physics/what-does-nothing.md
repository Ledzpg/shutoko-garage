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

## Formulas and code analysis

To say that a setting does nothing, we looked for who writes it and who reads it, in the game's files and program. These are written or stored, and the physics never reads them:

| Setting | Name in the game | What we found |
| :--- | :--- | :--- |
| Traction control strength | `trc_coef` | Written by `RefrectionSettingInfo`. Nobody reads it. |
| Downforce value | `ECarSetting::Downforce` | The function that applies the settings does not even have a case for it. |
| Stretched tire | `FrontTirePulling`, `RearTirePulling` | On the road, `Compute Wheel Offset` gets 0 instead. |
| Torque split with ACD | `TorqueBalane` | `ApplyLsdCenter` uses a fixed 0.5 when the differential is an ACD. |
| Horn | `IA_NIG_Horn` | Only in the list of controls. |
| AYC and S-AYC | `ComputeSplitRateByAYC` | Only `Apply Lsd Front Rear` calls it, and nothing calls that one. |
| Lock strength by LSD level | `lsd_lock_rate_coef` | It is read, but it is 1 at every level. |

### The math behind the slips

**Brake disc.** The game does `T⁴ − T_air`. The physical law is

```math
T^4 - T_{air}^4
```

**LSD with initial torque 0.** The differential is only created if `initial > 0` or if the car is AWD. Without it the [lock](brakes-differential-aero.md#differential) is zero.

**Rear spring.** `Compute Suspension Tune` uses `front_default_suspension_coef` on both axles.

---

[Contents](README.md) · Previous: [Traffic](traffic.md) · Next: [How the gear search works](optimizer.md)

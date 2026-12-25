"""Short explanations of the Vehicle Setup fields, shown as tooltips.

Each text says what the game does with the value. Facts come from the decoded game code; statements that are only common tuning advice are marked "(common advice)".
Status: None = active, "dead" = the game ignores the value.
"""

from __future__ import annotations

import re

from utils.i18n import help_text, tr

_H = {}  # base key -> (status, text)


def _add(key: str, text: str, status: str | None = None) -> None:
    _H[key] = (status, text.strip())


# ---- Alignment ----
_add("Camber", """
Tilts the top of the tire (negative = leaning inward). The game menu shows this value divided by 10: save -30 = menu -3, allowed -10 to +10.
In this game negative camber pushes the wheel outward, so the outer tire loses side force. But in many cars the suspension itself leans the wheel the other way as it compresses, and a little negative at the front corrects that.
In a simulation the best front value on the C1 was -2 to -3 in those cars and 0 to +2 in the others. The C1 and Wangan buttons already use the value of this car.
At the rear it hardly changes the time.""")
_add("Toe", """
Turns the wheels of an axle inward (positive, toe-in) or outward (negative, toe-out). 0 is neutral.
Each point is 1 degree, which is a lot: the tires drag sideways all the time.
In a simulation on the game's own roads any other value was slower, and it hardly helped when dodging. Keep it at 0.""")

# ---- Suspension ----
_add("Spring", """
Spring stiffness: rate = (value + 5) x 0.1 of the car's base spring.
Higher: stiffer, less body roll and pitch, quicker response, but bumps reach the body harder.
Lower: softer, more roll and dive, more weight shifting. Works together with the damper.""")
_add("Dumper", """
Damper strength: (value + 15) / 30 of the maximum.
Higher: body movements settle faster and the car feels firmer.
Lower: softer, but the body keeps bouncing after bumps.""")
_add("DumperBalance", """
How the damper force is split between rebound (the suspension extending) and compression: value % goes to rebound, the rest to compression. 50 = even.
Above 50: stronger hold when the suspension extends (after bumps, when the load leaves the wheel).
Below 50: more resistance when the suspension compresses (bumps, loading in corners and braking).""")
_add("Stabilizer", """
Anti-roll bar: 1x to 3x the car's base stiffness. It only acts when the left and right wheels are at different heights.
In this game it holds the body but does not move weight between the tires, so a stiff bar does not take grip from that axle.
Stiffer: the car turns in more when you brake in a corner, and runs a little wider on the throttle. Softer: calmer in both cases. Front and rear work the same way.""")
_add("RideHeight", """
Moves the body, negative = lower. The game menu shows this value divided by 10 (-5 to +5; save -30 = menu -3).
The effect is small. In a simulation, lower made the car a little calmer when braking or accelerating in a corner, with almost the same lap time.""")
_add("Downforce", "The game ignores this value. Real downforce comes from the car's data and the body part.", "dead")

# ---- Drivetrain ----
_add("TorqueBalane", """
All-wheel drive only. Percentage of drive torque sent to the REAR axle; the menu shows front:rear (20 = 80:20).
More rear: the car rotates more under power. More front: more stable, tends to understeer.
ATTESA E-TS cars start from this split and move torque forward when the rear slips; DCCD and ACD cars are driven by their controller under power.""")
_add("LSDInitialTorque", """
Differential preload, 0-10 (0% to 50%): the lock that is always present, even without torque.
Higher: the diff locks sooner and harder at small wheel-speed differences.
Warning: on 2WD cars, 0 here means the game does not create the LSD at all, even if Ratio is 10.""")
_add("LSDRatio", """
How strongly the differential can lock, 0-10 (0% to 100% of the maximum lock).
Higher: stronger lock when the wheels turn at different speeds, so more traction on exit but more resistance to turning.""")
_add("LSDType", """
When the differential locks.
1 way: only under acceleration.
1.5 way: under acceleration, and about half as much when lifting or braking.
2 way: equally in both directions (more stable on lift-off and braking, but more understeer on entry; common advice).""")
_add("LSDCenter", """
Center differential (all-wheel drive cars with a plain LSD center only).
Preload / ratio work like the front and rear LSD. ATTESA E-TS, DCCD and ACD cars use a controller instead and ignore these two values.""")

# ---- Brakes and aids ----
_add("BrakeBalane", """
Brake force on this axle: 0 = full, -10 = 60% (the game blends from 0.6 to 1.0).
Lowering the rear sends more braking to the front (stable, but the front can lock or push).
Lowering the front sends more to the rear (the car rotates, but the rear can lock).""")
_add("TractionControl", "The game never reads this slider. Only the TCS switch below has an effect.", "dead")
_add("TCS", """
Traction control switch (1 = on).
On: when a driven tire spins, its drive force is held at the grip limit, and the throttle is trimmed when two or more driven wheels slip.
Off: a tire that slips loses its forward and side force on that frame, so wheelspin hurts both acceleration and cornering.""")
_add("ABS", """
ABS switch (1 = on).
On: while braking above about 7 km/h the game limits braking to 80% of the tire's grip so the wheels do not lock fully.""")

# ---- Wheel offset and tires ----
_add("Offset", """
Moves the wheels in or out. The game menu shows this value divided by 10 (0 to 10; save 100 = menu 10).
More offset makes the track a few centimeters wider, but that changes almost nothing: about 0.1 s in a simulated C1 lap from 0 to 10. Choose it by the look.""")
_add("TireCompound", """
Tire compound, the same for the four wheels, as in the game. New-tire driving grip: Soft x1.2, Medium x1.1, Hard x1.0. In corners the three are almost the same.
Life: Soft 80, Medium 140, Hard 200. Grip starts to fall at half of it.
The editor's launch and traction estimates use the compound.""")
_add("TireSize", """
Tire size value stored in the save (width, aspect ratio or rim size).
The menu offers only the sizes this car allows in the game: rim from stock -2 to +2 inch (per car), width from stock up to the car's maximum in steps of 5 mm. The aspect ratio is not chosen: the game recomputes it to keep the stock outer radius.""")
_add("TirePulling", """
Tire stretch. It is the "Tire width" slider of the game's alignment screen, which only goes down from 0 (0 = normal, 60 = most stretched): it makes the tire narrower on the wheel, for the stretched-tire look. It is also part of the wheel offset calculation (0.1 x pulling).
Mainly a look and track-width value; its effect on handling was not analyzed.""")
_add("BrakeDisc", """
Brake disc size in percent of the stock disc. The game limits it by the rim: from (stock rim -2) / stock rim up to (current rim +2) / stock rim. Its effect was not analyzed.
Disc heat in the game only changes the glow and the squeal; there is no brake fade, so a hot disc does not brake less.""")

# ---- Gearing ----
_add("Gear", """
Ratio of this gear. A higher number is a shorter gear: more acceleration, lower top speed in that gear.
The speed at the right is the top speed in this gear at the redline. The light band on the slider is the game's recommended range.""")
_add("FinalGear", """
Multiplies every gear. A higher number shortens all gears (faster acceleration, lower top speed).
The light band on the slider is the game's recommended range.""")
_add("Reverse", "Ratio of reverse gear. It does not change forward acceleration or top speed. The speed on the right is the estimate at the redline (the game does not show it).")

_STATUS_NOTE = {
    "dead": "No effect in the game.\n",
}


def _base_key(name: str) -> str | None:
    if name.startswith("set_"):
        key = name[4:]
        if key.startswith("LSDCenter"):
            return "LSDCenter"
        if re.fullmatch(r"LSD(Front|Rear)InitialTorque", key):
            return "LSDInitialTorque"
        if re.fullmatch(r"LSD(Front|Rear)Ratio", key):
            return "LSDRatio"
        if key in ("LSDTypeFront", "LSDTypeRear"):
            return "LSDType"
        return re.sub(r"(Front|Rear)$", "", key)
    if re.fullmatch(r"tire_(front|rear)_type", name):
        return "TireCompound"
    m = re.fullmatch(r"tire_(front|rear)_(\w+)", name)
    if m:
        return "TirePulling" if m.group(2).startswith("Pulling") else "TireSize"
    if re.fullmatch(r"brake_(front|rear)_\w+", name):
        return "BrakeDisc"
    if re.fullmatch(r"gear\d+", name):
        return "Gear"
    return {"final": "FinalGear", "reverse": "Reverse"}.get(name)


def help_for(name: str):
    """(status, tooltip text) for a form field name, or None when there is nothing to say."""
    base = _base_key(name) or ""
    entry = _H.get(base)
    if entry is None:
        return None
    status, text = entry
    return status, tr(_STATUS_NOTE.get(status, "")) + help_text(base, text)

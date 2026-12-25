"""Short explanations of the Vehicle Setup fields, shown as tooltips.

Each text says what the game does with the value. Facts come from the decoded game code; a statement that is only common tuning advice starts with "As a rule".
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
Tilts the top of the tire: negative leans it inward, positive outward.
In this game negative camber pushes the wheel outward, so the outer tire loses side force. But in many cars the suspension itself leans the wheel the other way as it compresses, and a little negative at the front corrects that.
In a simulation the best front value on the C1 was -2 to -3 in those cars and 0 to +2 in the others. The C1 and Wangan buttons already use the value of this car.
At the rear it hardly changes the time.""")
_add("Toe", """
Turns the wheels of an axle inward (positive, toe-in) or outward (negative, toe-out). 0 is neutral.
Each point is 1 degree, which is a lot: the tires drag sideways all the time.
In a simulation on the game's own roads any other value was slower, and it hardly helped when dodging. Keep it at 0.""")

# ---- Suspension ----
_add("Spring", """
Spring stiffness. 0 is the car's own spring; better suspension parts make the whole range stiffer.
Higher: stiffer; the body leans, dives and squats less and reacts quicker, but feels the bumps more.
Lower: softer; the body moves more and takes the bumps better. Works together with the damper.""")
_add("Dumper", """
Damper strength. 0 is the car's normal force; -15 is about a third of it and +15 almost double.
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
Raises or lowers the body: negative is lower.
The effect is small. In a simulation, lower made the car a little calmer when braking or accelerating in a corner, with almost the same lap time.""")
_add("Downforce", "The game ignores this value. Real downforce comes from the car's data and the body part.", "dead")

# ---- Drivetrain ----
_add("TorqueBalane", """
All-wheel drive only. Percentage of drive torque sent to the REAR axle; the menu shows front:rear (20 = 80:20).
More rear: the car rotates more under power. More front: more stable, tends to run wide (understeer).
ATTESA E-TS cars start from this split and move torque forward when the rear slips; on DCCD and ACD cars the car itself changes the split when you accelerate.""")
_add("LSDInitialTorque", """
Differential preload, 0-10 (0% to 50%): the lock that is always present, even without torque.
Higher: the diff locks sooner and harder at small wheel-speed differences.
Warning: on 2WD cars, 0 here means the game does not create the LSD at all, even if Lock is 10.""")
_add("LSDRatio", """
How strongly the differential can lock, 0-10 (0% to 100% of the maximum lock).
Higher: stronger lock when the wheels turn at different speeds, so more traction on exit but more resistance to turning.""")
_add("LSDType", """
When the differential locks.
1 way: only under acceleration.
1.5 way: under acceleration, and about half as much when lifting or braking.
2 way: equally in both cases. As a rule, that is steadier when you lift or brake, but the car runs wider on corner entry.""")
_add("LSDCenter", """
Center differential (all-wheel drive cars with a plain LSD center only).
Pre-load and lock work like the front and rear LSD. On ATTESA E-TS, DCCD and ACD cars an electronic center differential does the work, and these two values are ignored.""")

# ---- Brakes and aids ----
_add("BrakeBalane", """
Brake force on this axle: 0 is full force, -10 is 60%.
It only takes force away from this axle; the other one does not brake harder.
Less at the rear keeps the car stable. Less at the front leaves the front tires more grip to turn.
The tires still set the limit: force beyond their grip only locks the wheel.""")
_add("TractionControl", "The game never reads this slider. Only the TCS switch below has an effect.", "dead")
_add("TCS", """
Traction control.
On: when a driven tire spins, its drive force is held at the grip limit, and the throttle is trimmed when two or more driven wheels slip.
Off: while a tire spins it gives no force at all, forward or sideways, so both acceleration and cornering suffer.""")
_add("ABS", """
Anti-lock brakes.
On: while braking above about 7 km/h the game limits braking to 80% of the tire's grip so the wheels do not lock fully.""")

# ---- Wheel offset and tires ----
_add("Offset", """
Moves the wheels in or out: a higher number puts them further out.
More offset makes the track a few centimeters wider, but that changes almost nothing: about 0.1 s in a simulated C1 lap from 0 to 10. Choose it by the look.""")
_add("TireCompound", """
Tire compound, the same for the four wheels, as in the game. New-tire driving grip: Soft x1.2, Medium x1.1, Hard x1.0. In corners the three are almost the same.
Life: Medium lasts 1.75 times as long as Soft, and Hard 2.5 times. Grip starts to fall halfway through it.
The launch estimates in this program take the compound into account.""")
_add("TireSize", """
Tire width, rim size or profile.
Only the sizes the game accepts on this car are offered: a rim up to 2 inches smaller or larger than stock, depending on the car, and a width from stock up to the car's maximum, in steps of 5 mm.
You do not choose the profile: the game works it out to keep the outside size of the stock tire.""")
_add("TirePulling", """
How far the tire is stretched over the wheel, from 0 (normal) to 60 (most). It is the "Tire width" slider of the game's alignment screen.
It makes the tire narrower and moves the wheel a little, mostly for the look. We did not study its effect on handling.""")
_add("BrakeDisc", """
Size of the brake disc, in % of the stock one. The smallest and largest sizes depend on the rim.
It does not change the braking force, which comes from the brake part. A hot disc glows and squeals, but does not brake less.""")

# ---- Gearing ----
_add("Gear", """
Ratio of this gear. A higher number is a shorter gear: more acceleration, lower top speed in that gear.
The speed on the right is the top speed in this gear, at the rev limit. The thick part of the bar is the range the game recommends.""")
_add("FinalGear", """
Multiplies every gear. A higher number shortens all gears (faster acceleration, lower top speed).
The thick part of the bar is the range the game recommends.""")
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

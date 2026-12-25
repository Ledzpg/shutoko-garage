"""Setup suggestions from a driving symptom ("understeer on corner entry", "rear locks when braking"...).

Each symptom is a short list of small changes to the car's setting values. The directions come from
a simulation of the game's own physics (see docs/physics/suspension.md); the step sizes are
conservative rules of thumb and are NOT tested in the game. Nothing here touches the save: the editor
shows the proposal and, if asked, fills the form (the usual Save writes it).

Texts are English and are translated with utils.i18n (the catalogue is utils/lang/<code>.py).
"""

from __future__ import annotations

# Value range of each setting as stored in the save
RANGES = {
    "RideHeight": (-50, 50), "Spring": (-5, 5), "Dumper": (-15, 15), "DumperBalance": (0, 100),
    "Stabilizer": (-5, 5), "Camber": (-100, 100), "Toe": (-5, 5), "BrakeBalane": (-10, 0),
    "TorqueBalane": (0, 100), "TCS": (0, 1), "ABS": (0, 1),
    "LSDFrontInitialTorque": (0, 10), "LSDFrontRatio": (0, 10),
    "LSDRearInitialTorque": (0, 10), "LSDRearRatio": (0, 10),
    "LSDTypeFront": (0, 2), "LSDTypeRear": (0, 2),
}

STRENGTHS = ("Slight", "Moderate", "Strong")      # step multipliers 1 / 2 / 3
DEFAULT_STRENGTH = 1                              # index into STRENGTHS (Moderate)

# Rule: (setting key, change, reason, drives)
#   change = number            -> added to the current value, multiplied by the strength (1, 2 or 3)
#          = ("set", value)    -> forced to that value
#          = ("shift", n)      -> LSD type moved n positions (1 way < 1.5 way < 2 way), not scaled
#          = ("best",)         -> moved toward the best known value of this car (the ``best`` argument)
#   drives = None (all cars) or a tuple of "FWD", "RWD", "AWD"
SYMPTOMS = {
    "understeer_entry": {
        "title": "Understeer on corner entry",
        "rules": [
            ("StabilizerFront", +1, "Stiffer bars make the car turn in more when you brake.", None),
            ("StabilizerRear", +1, "Stiffer bars make the car turn in more when you brake.", None),
            ("CamberFront", ("best",), "This is the camber where this car corners best.", None),
            ("BrakeBalaneFront", -1, "Less front braking while turning in stops the front from pushing.", None),
            ("LSDTypeRear", ("shift", -1), "A rear LSD that locks less off the throttle lets the car turn in more freely.", ("RWD", "AWD")),
        ],
    },
    "understeer_mid": {
        "title": "Understeer in mid-corner",
        "rules": [
            ("CamberFront", ("best",), "This is the camber where this car corners best.", None),
            ("ToeFront", ("set", 0), "Any toe makes the tires drag sideways.", None),
            ("TorqueBalane", +5, "Sending more torque to the rear helps the car rotate.", ("AWD",)),
        ],
        "note": "In this game the front tires are almost always the limit. Better tires help more than any setting.",
    },
    "understeer_exit": {
        "title": "Understeer on corner exit (on power)",
        "rules": [
            ("StabilizerFront", -1, "Softer bars make the car run less wide on the throttle.", None),
            ("StabilizerRear", -1, "Softer bars make the car run less wide on the throttle.", None),
            ("SpringFront", -1, "A softer front spring makes the car run less wide on the throttle.", None),
            ("CamberFront", ("best",), "This is the camber where this car corners best.", None),
            ("LSDFrontRatio", -1, "A less locked front diff stops it pulling the nose straight.", ("FWD",)),
            ("LSDRearRatio", -1, "A less locked rear diff lets the rear wheels turn at different speeds, so the car rotates.", ("RWD", "AWD")),
            ("TorqueBalane", +5, "Sending more torque to the rear helps the car rotate.", ("AWD",)),
        ],
    },
    "oversteer_entry": {
        "title": "Oversteer on corner entry",
        "rules": [
            ("StabilizerFront", -1, "Softer bars keep the car calmer when you brake or lift in a corner.", None),
            ("StabilizerRear", -1, "Softer bars keep the car calmer when you brake or lift in a corner.", None),
            ("SpringFront", -1, "A softer front spring keeps the car calmer when you brake in a corner.", None),
            ("BrakeBalaneRear", -1, "Less rear braking keeps the rear planted.", None),
            ("ABS", ("set", 1), "ABS stops the wheels from locking while you brake and turn.", None),
            ("LSDTypeRear", ("shift", +1), "A rear LSD that also locks off the throttle (2 way) steadies the rear when you lift or brake.", ("RWD", "AWD")),
        ],
    },
    "oversteer_exit": {
        "title": "Oversteer on corner exit (on power)",
        "rules": [
            ("LSDRearRatio", -1, "A less locked rear diff makes the rear break away more gently.", ("RWD", "AWD")),
            ("LSDRearInitialTorque", -1, "Less pre-load in the rear diff softens the sudden grip loss.", ("RWD", "AWD")),
            ("SpringRear", -1, "A softer rear spring helps the rear tires put the power down.", None),
            ("TCS", ("set", 1), "Traction control keeps the driven wheels at the grip limit.", None),
            ("TorqueBalane", -5, "Sending more torque to the front takes load off the rear tires.", ("AWD",)),
        ],
    },
    "wheelspin": {
        "title": "Wheelspin when accelerating",
        "rules": [
            ("TCS", ("set", 1), "Traction control keeps the driven wheels at the grip limit.", None),
            ("SpringFront", -1, "A softer front spring helps the front tires put the power down.", ("FWD",)),
            ("SpringRear", -1, "A softer rear spring helps the rear tires put the power down.", ("RWD", "AWD")),
            ("LSDFrontInitialTorque", +1, "More pre-load makes both front wheels pull together.", ("FWD", "AWD")),
            ("LSDRearInitialTorque", +1, "More pre-load makes both rear wheels pull together.", ("RWD", "AWD")),
        ],
        "note": "If it still spins, try a softer tire compound (Tires section).",
    },
    "inside_spin": {
        "title": "Inside wheel spins in tight corners",
        "rules": [
            ("LSDFrontRatio", +2, "A more locked front diff sends torque to the wheel that still has grip.", ("FWD", "AWD")),
            ("LSDFrontInitialTorque", +1, "More pre-load makes both front wheels pull together.", ("FWD", "AWD")),
            ("LSDRearRatio", +2, "A more locked rear diff sends torque to the wheel that still has grip.", ("RWD", "AWD")),
            ("LSDRearInitialTorque", +1, "More pre-load makes both rear wheels pull together.", ("RWD", "AWD")),
        ],
        "note": "More lock also adds understeer in slow corners; go back one step if the car stops turning.",
    },
    "brake_unstable": {
        "title": "Rear steps out when braking",
        "rules": [
            ("BrakeBalaneRear", -1, "Less rear braking sends more braking to the front and keeps the rear stable.", None),
            ("ABS", ("set", 1), "ABS stops the wheels from locking.", None),
            ("LSDTypeRear", ("shift", +1), "A rear LSD that locks off the throttle (2 way) steadies the rear under braking.", ("RWD", "AWD")),
        ],
    },
    "front_locks": {
        "title": "Front locks or pushes when braking",
        "rules": [
            ("BrakeBalaneFront", -1, "Less front braking leaves the front tires more grip to turn.", None),
            ("ABS", ("set", 1), "ABS stops the wheels from locking.", None),
            ("SpringFront", +1, "A stiffer front spring limits nose dive, so the front load stays steadier.", None),
        ],
    },
    "too_much_roll": {
        "title": "Too much body roll",
        "rules": [
            ("SpringFront", +1, "A stiffer spring reduces roll.", None),
            ("SpringRear", +1, "A stiffer spring reduces roll.", None),
            ("StabilizerFront", +1, "A stiffer bar reduces roll.", None),
            ("StabilizerRear", +1, "A stiffer bar reduces roll.", None),
            ("DumperFront", +1, "More damping slows the roll down.", None),
            ("DumperRear", +1, "More damping slows the roll down.", None),
        ],
        "note": "Front and rear change together, so the balance of the car stays the same.",
    },
    "too_stiff": {
        "title": "Too stiff: skips on bumps",
        "rules": [
            ("SpringFront", -1, "A softer spring absorbs bumps better.", None),
            ("SpringRear", -1, "A softer spring absorbs bumps better.", None),
            ("DumperFront", -1, "Less damping lets the wheel follow the road.", None),
            ("DumperRear", -1, "Less damping lets the wheel follow the road.", None),
            ("RideHeightFront", +1, "A little more ride height avoids bottoming out.", None),
            ("RideHeightRear", +1, "A little more ride height avoids bottoming out.", None),
        ],
    },
    "bouncy": {
        "title": "Bounces after bumps (floaty)",
        "rules": [
            ("DumperFront", +1, "More damping settles the body faster.", None),
            ("DumperRear", +1, "More damping settles the body faster.", None),
            ("DumperBalanceFront", +3, "More of the damping is applied while the suspension extends back.", None),
            ("DumperBalanceRear", +3, "More of the damping is applied while the suspension extends back.", None),
        ],
    },
    "dive_squat": {
        "title": "Nose dives and rear squats",
        "rules": [
            ("SpringFront", +1, "A stiffer spring limits the pitch movement.", None),
            ("SpringRear", +1, "A stiffer spring limits the pitch movement.", None),
            ("DumperBalanceFront", -3, "More of the damping is applied while the suspension compresses.", None),
            ("DumperBalanceRear", -3, "More of the damping is applied while the suspension compresses.", None),
        ],
    },
    "high_speed_unstable": {
        "title": "Twitchy at high speed (Wangan)",
        "rules": [
            ("StabilizerFront", -1, "Softer bars keep the car calmer when you brake or lift in a corner.", None),
            ("StabilizerRear", -1, "Softer bars keep the car calmer when you brake or lift in a corner.", None),
            ("ToeFront", ("set", 0), "Any toe makes the tires drag sideways.", None),
            ("ToeRear", ("set", 0), "Any toe makes the tires drag sideways.", None),
            ("DumperFront", +1, "More damping calms the body in fast direction changes.", None),
            ("DumperRear", +1, "More damping calms the body in fast direction changes.", None),
            ("LSDRearInitialTorque", +1, "More pre-load keeps both rear wheels pulling together.", ("RWD", "AWD")),
            ("TorqueBalane", -5, "Sending more torque to the front adds stability.", ("AWD",)),
        ],
    },
}

ORDER = tuple(SYMPTOMS)


def drive_of(keys) -> str:
    """Fallback guess of the drive layout when the car is not known: only AWD cars have TorqueBalane."""
    return "AWD" if "TorqueBalane" in set(keys) else "RWD"


def _unit(key: str) -> int:
    """Save units per menu step: the game shows camber and ride height divided by 10, and the rules
    below are written in menu steps (-2 camber = two clicks of the game's slider)."""
    return 10 if key.startswith(("Camber", "RideHeight")) else 1


def _range(key: str):
    if key in RANGES:
        return RANGES[key]
    for base in ("RideHeight", "DumperBalance", "Dumper", "Spring", "Stabilizer", "Camber", "Toe",
                 "BrakeBalane"):
        if key.startswith(base):
            return RANGES[base]
    return None


def suggest(symptom: str, current: dict, strength: int = DEFAULT_STRENGTH,
            drive: str | None = None, best: dict | None = None) -> dict:
    """Changes proposed for a symptom.

    ``current`` maps setting keys to their numbers (what the form holds). ``strength`` indexes
    STRENGTHS; ``drive`` is "FWD", "RWD" or "AWD" (guessed from the settings when omitted). Returns {"changes": [(key, old, new, reason), ...], "note": str|None, "drive": str}.
    Settings the car does not have, and changes that would not move the value, are left out.
    """
    spec = SYMPTOMS[symptom]
    drive = drive or drive_of(current)
    factor = max(0, min(strength, len(STRENGTHS) - 1)) + 1
    changes = []
    for key, change, reason, drives in spec["rules"]:
        if key not in current or (drives and drive not in drives):
            continue
        old = current[key]
        if isinstance(change, tuple) and change[0] == "set":
            new = change[1]
        elif isinstance(change, tuple) and change[0] == "best":
            goal = (best or {}).get(key)
            if goal is None:
                continue
            reach = factor * _unit(key)
            new = old + max(-reach, min(reach, goal - old))
        elif isinstance(change, tuple):                       # LSD type shift
            new = old + change[1]
        else:
            new = old + change * factor * _unit(key)
        bounds = _range(key)
        if bounds:
            new = min(max(new, bounds[0]), bounds[1])
        if _unit(key) > 1 and not isinstance(change, tuple):
            new = round(new / _unit(key)) * _unit(key)       # land on a value the game's menu offers
        new = int(round(new))
        if new != int(round(old)):
            changes.append((key, int(round(old)), new, reason))
    return {"changes": changes, "note": spec.get("note"), "drive": drive}

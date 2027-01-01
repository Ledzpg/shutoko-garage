"""Names and conversions of the per-car setup stored in the save (paint, plate, suspension,
gearing, tires, brakes).

The functions here work on one car "struct" (the dict found at
MyCars_0 -> Map[i] -> value -> Struct -> Struct) and know nothing about the GUI
or about how the JSON is loaded/saved.
"""

from utils.i18n import T, t, tr

PLATE_PREFIX = "ECarLicensePlateArea::"
TIRE_PREFIX = "ECarTireType::"

# Values found in the game executable
TIRE_TYPES = ("Soft", "Medium", "Hard")

# LSD type is stored as a number. The game's settings screen has three buttons
# labelled 1way / 1.5way / 2way (ST_Setting 71-73), so 0/1/2 follow that order.
LSD_TYPE_KEYS = ("LSDTypeFront", "LSDTypeRear")
LSD_TYPE_LABELS = ("1 way", "1.5 way", "2 way")


def lsd_type_label(value: int) -> str:
    return LSD_TYPE_LABELS[value] if 0 <= value < len(LSD_TYPE_LABELS) else str(value)


# (section, ECarSetting key, label). The keys are the game's own names
# (including its "Dumper" and "Balane" spellings).
SETTING_FIELDS = [
    ("Alignment", "CamberFront", "Camber front"),
    ("Alignment", "CamberRear", "Camber rear"),
    ("Alignment", "ToeFront", "Toe front"),
    ("Alignment", "ToeRear", "Toe rear"),
    ("Suspension", "SpringFront", "Spring front"),
    ("Suspension", "SpringRear", "Spring rear"),
    ("Suspension", "DumperFront", "Damper front"),
    ("Suspension", "DumperRear", "Damper rear"),
    ("Suspension", "DumperBalanceFront", "Damper balance front"),
    ("Suspension", "DumperBalanceRear", "Damper balance rear"),
    ("Suspension", "StabilizerFront", "Stabilizer front"),
    ("Suspension", "StabilizerRear", "Stabilizer rear"),
    ("Suspension", "RideHeightFront", "Ride height front"),
    ("Suspension", "RideHeightRear", "Ride height rear"),
    ("Suspension", "Downforce", "Downforce"),
    ("Wheel offset", "OffsetFront", "Offset front"),
    ("Wheel offset", "OffsetRear", "Offset rear"),
    ("Brakes and aids", "BrakeBalaneFront", "Brake balance front"),
    ("Brakes and aids", "BrakeBalaneRear", "Brake balance rear"),
    ("Brakes and aids", "TractionControl", "Traction control"),
    ("Brakes and aids", "TCS", "TCS"),
    ("Brakes and aids", "ABS", "ABS"),
    ("Differential (LSD)", "LSDFrontInitialTorque", "LSD front initial torque"),
    ("Differential (LSD)", "LSDFrontRatio", "LSD front ratio"),
    ("Differential (LSD)", "LSDTypeFront", "LSD front type"),
    ("Differential (LSD)", "LSDCenterInitialTorque", "LSD center initial torque"),
    ("Differential (LSD)", "LSDCenterRatio", "LSD center ratio"),
    ("Differential (LSD)", "LSDRearInitialTorque", "LSD rear initial torque"),
    ("Differential (LSD)", "LSDRearRatio", "LSD rear ratio"),
    ("Differential (LSD)", "LSDTypeRear", "LSD rear type"),
    ("Differential (LSD)", "TorqueBalane", "Torque balance (front/rear)"),
]

# The game's tune screen shows some values divided by 10 (save -30 = menu -3). Everything inside the
# program (profiles, suggestions, the save) keeps the save's numbers; only the form converts.
DISPLAY_SCALE = {"CamberFront": 10, "CamberRear": 10, "RideHeightFront": 10, "RideHeightRear": 10,
                 "OffsetFront": 10, "OffsetRear": 10}


PULLING_RANGE = (0, 60)               # the "tire width" slider of the game's alignment screen

TIRE_FIELDS = [
    ("Width_0", "Width"),
    ("AspectRatio_0", "Aspect ratio"),
    ("Inchi_0", "Rim (inch)"),
    ("Pulling_0", "Pulling"),
]

BRAKE_FIELDS = [
    ("RotorScale_0", "Rotor scale"),
    ("CaliperAngle_0", "Caliper angle"),
]

PLATE_NUMBERS = [
    ("PlateCategory_0", "Plate category"),
    ("PlaceNameIndex_0", "Place name index"),
    ("ClassNumber100_0", "Class number, hundreds"),
    ("ClassNumber010_0", "Class number, tens"),
    ("ClassNumber001_0", "Class number, units"),
    ("CharactorIndex_0", "Hiragana/letter index"),
    ("IndividualNumber1000_0", "Number, thousands"),
    ("IndividualNumber0100_0", "Number, hundreds"),
    ("IndividualNumber0010_0", "Number, tens"),
    ("IndividualNumber0001_0", "Number, units"),
    ("IndividualNumberHyphen_0", "Hyphen"),
]


# ---------- colour helpers (the save stores linear RGB, the UI uses sRGB) ----------
def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def linear_to_hex(color: dict) -> str:
    r, g, b = (round(linear_to_srgb(color[k]) * 255) for k in ("r", "g", "b"))
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_linear(text: str, alpha: float = 1.0) -> dict:
    text = text.strip().lstrip("#")
    if len(text) != 6:
        raise ValueError(tr("Color must look like #RRGGBB"))
    r, g, b = (int(text[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return {"r": srgb_to_linear(r), "g": srgb_to_linear(g),
            "b": srgb_to_linear(b), "a": alpha}


# ---------- small accessors ----------
def _settings_map(car: dict) -> list[dict]:
    return car["SettingInfo_0"]["Struct"]["Struct"]["Settings_0"]["Map"]


def _transmission(car: dict) -> dict:
    return car["SettingInfo_0"]["Struct"]["Struct"]["transmission_0"]["Struct"]["Struct"]


# ---------- read ----------
# ---------- validate + write ----------

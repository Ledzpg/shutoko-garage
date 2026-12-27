"""Reads the values stored in blueprints: the variables a blueprint declares and what each object sets.

Used by extract_map_data.py. The game stores only the values, in the order the variables were declared,
so the declarations have to be read first. post_process_fields.txt has the order of Unreal's own
PostProcessSettings, which is not in the game archives.
"""
import re
import struct
from pathlib import Path

import extract_models as em

NUMBERS = {"Double": "d", "Float": "f", "Int": "i", "Bool": "B", "Byte": "B", "Int64": "q", "UInt32": "I", "Int8": "b", "UInt16": "H"}
FIXED = {"LinearColor": "4f", "Vector": "3d", "Vector2D": "2d", "Rotator": "3d", "Color": "4B", "Vector4": "4d", "Guid": "4I",
         "DateTime": "q", "Timespan": "q", "IntPoint": "2i", "Quat": "4d"}


class Field:
    """A declared variable: type, name, struct or enumeration, and the type of its items (key and value in a map)."""
    def __init__(self, kind, name, of="", item=None, value=None):
        self.kind, self.name, self.of, self.item, self.value = kind, name, of, item, value


def integer(b, at):
    return struct.unpack_from("<i", b, at)[0]


def read_header(b, at=0):
    """Numbers of the properties that are present, which of them are zero, and where the values start."""
    present, zero, masked, slot, mask_bits = [], set(), [], 0, 0
    while True:
        word, = struct.unpack_from("<H", b, at)
        at += 2
        slot += word & 127
        count = word >> 9
        slots = range(slot, slot + count)
        present += slots
        if word & 128:
            masked += slots
            mask_bits += count
        slot += count
        if word & 256:
            break
    if mask_bits:
        size = 1 if mask_bits <= 8 else 2 if mask_bits <= 16 else 4 * ((mask_bits + 31) // 32)
        bits = int.from_bytes(b[at:at + size], "little")
        zero = {s for i, s in enumerate(masked) if bits >> i & 1}
        at += size
    return present, zero, at


def read_field(p, b, at):
    kind, zero, name, number, _ = struct.unpack_from("<4iI", b, at)
    if zero or not 0 <= kind < len(p.names) or not p.names[kind].endswith("Property") or not 0 <= name < len(p.names) or number < 0:
        raise ValueError("not a variable")
    f = Field(p.names[kind][:-8], p.name(name, number))
    items, size = struct.unpack_from("<2i", b, at + 20)
    if not 1 <= items < 64 or not 0 <= size < 100000:
        raise ValueError("not a variable")
    at += 47
    if f.kind == "Bool":
        at += 6
    elif f.kind in ("Class", "SoftClass"):
        at += 8
    elif f.kind in ("Array", "Set"):
        f.item, at = read_field(p, b, at)
    elif f.kind == "Map":
        f.item, at = read_field(p, b, at)
        f.value, at = read_field(p, b, at)
    elif f.kind in ("Object", "WeakObject", "LazyObject", "SoftObject", "Interface", "Struct", "Byte", "Enum") or "Delegate" in f.kind:
        f.of = p.ref(integer(b, at))
        at += 4
        if f.kind == "Enum":
            f.item, at = read_field(p, b, at)
    return f, at


def declared(base, limit=3000):
    """The variables a blueprint or a structure made in the editor declares, in order."""
    p = em.Package(base)
    b = next(e[3] for e in p.exports if p.ref(e[0]) in ("BlueprintGeneratedClass", "UserDefinedStruct"))
    for start in range(len(b) - 60):
        count = integer(b, start)
        if 1 <= count < limit:
            found, at = [], start + 4
            try:
                for _ in range(count):
                    f, at = read_field(p, b, at)
                    f.name = re.sub(r"_\d+_[0-9A-F]{32}$", "", f.name)
                    found.append(f)
                return found
            except (ValueError, struct.error, IndexError):
                pass
    return []


class Reader:
    def __init__(self, files):
        self.files = files
        bound = [Field("Byte", "Type"), Field("Float", "Value")]
        self.structs = {
            "FloatRangeBound": bound,
            "FloatRange": [Field("Struct", "LowerBound", "FloatRangeBound"), Field("Struct", "UpperBound", "FloatRangeBound")],
            "RandomStream": [Field("Int", "InitialSeed"), Field("Int", "Seed")],
            "WeightedBlendable": [Field("Float", "Weight"), Field("Object", "Object")],
            "WeightedBlendables": [Field("Array", "Array", item=Field("Struct", "", "WeightedBlendable"))],
            "MatteBoxFlag": [Field("Float", "Pitch"), Field("Float", "Roll"), Field("Float", "Length")]}
        lines = (Path(__file__).with_name("post_process_fields.txt")).read_text(encoding="utf-8").splitlines()
        self.structs["PostProcessSettings"] = []
        for line in lines:
            if line and not line.startswith("#"):
                kind, name = line.split()
                kind, _, of = kind.partition(":")
                self.structs["PostProcessSettings"].append(Field(kind, name, of))

    def structure(self, p, b, at, name):
        if name not in self.structs:
            base = next((v for k, v in self.files.items() if k.endswith("/" + name.lower())), None)
            self.structs[name] = declared(base, 300) if base else []
        fields, out = self.structs[name], {}
        present, zero, at = read_header(b, at)
        for slot in present:
            if slot >= len(fields):
                if slot in zero:
                    continue
                raise ValueError("unknown structure " + name)
            if slot in zero:
                out[fields[slot].name] = 0
            else:
                out[fields[slot].name], at = self.value(p, b, at, fields[slot])
        return out, at

    def value(self, p, b, at, f, inside=False):
        kind = f.kind
        if inside and kind in ("Byte", "Enum") and f.of:             # inside lists the name is stored, not the number
            return p.name(*struct.unpack_from("<2i", b, at)), at + 8
        if kind in NUMBERS:
            v, = struct.unpack_from("<" + NUMBERS[kind], b, at)
            return v, at + struct.calcsize("<" + NUMBERS[kind])
        if kind == "Enum":
            return self.value(p, b, at, f.item) if f.item else (b[at], at + 1)
        if kind in ("Object", "Class", "WeakObject", "Interface"):
            return p.ref(integer(b, at)), at + 4
        if kind == "Name":
            return p.name(*struct.unpack_from("<2i", b, at)), at + 8
        if kind == "SoftObject":
            return p.name(*struct.unpack_from("<2i", b, at + 8)), at + 20 + integer(b, at + 16)
        if kind == "Str":
            n = integer(b, at)
            return (b[at + 4:at + 3 + n].decode("latin1") if n > 0 else ""), at + 4 + (n if n > 0 else -2 * n)
        if kind == "Struct":
            if f.of in FIXED:
                return struct.unpack_from("<" + FIXED[f.of], b, at), at + struct.calcsize("<" + FIXED[f.of])
            return self.structure(p, b, at, f.of)
        if kind in ("Array", "Set", "Map"):
            if kind != "Array":                                      # first, the items taken out of the original list
                removed = integer(b, at)
                at += 4
                for _ in range(removed):
                    _, at = self.value(p, b, at, f.item, True)
            count, out = integer(b, at), []
            at += 4
            if not 0 <= count < 5000:
                raise ValueError("list")
            for _ in range(count):
                v, at = self.value(p, b, at, f.item, True)
                if kind == "Map":
                    x, at = self.value(p, b, at, f.value, True)
                    v = (v, x)
                out.append(v)
            return (dict(out) if kind == "Map" else out), at
        if "Delegate" in kind:
            return "", at + 4 + 12 * integer(b, at)
        raise ValueError(kind)

    def values(self, p, export, fields):
        """(name, value) of everything an object sets. Stops at the properties of the engine, or at an unknown type."""
        b = export[3]
        present, zero, at = read_header(b)
        for slot in present:
            if slot >= len(fields):
                return
            if slot in zero:
                yield fields[slot].name, 0
                continue
            try:
                v, at = self.value(p, b, at, fields[slot])
            except (ValueError, struct.error, IndexError) as problem:
                print(f"  stopped at {fields[slot].name} of {export[2]}: {problem}")
                return
            yield fields[slot].name, v

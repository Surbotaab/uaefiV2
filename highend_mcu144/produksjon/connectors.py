"""Check the actual P19 CAM output against TE customer drawings, in mm."""

import sys, re
from pathlib import Path

cam = Path(sys.argv[1]) / "cam"


def holes(kind):
    tools = {}
    result = set()
    for line in (cam / f"P19-{kind}.drl").read_text().splitlines():
        if line.startswith("T"):
            if "C" in line:
                key, diameter = line.split("C")
                tools[key] = float(diameter)
            else:
                size = tools[line]
        elif line.startswith("X") and "G85" not in line:
            x, y = line[1:].split("Y")
            result.add((float(x), -float(y), size))
    return result


pins, mounting = holes("PTH"), holes("NPTH")
for ref, x, y, angle in [
    ("J1", 138, 33.5, 90),
    ("J2", 20.5, 39, -90),
    ("J3", 57, 118, 0),
    ("J4", 160, 98.5, 90),
    ("J5", 105, 118, 0),
]:

    def point(u, v, d):
        dx, dy = {90: (v, -u), -90: (-v, u), 0: (u, v)}[angle]
        return (round(x + dx, 5), round(y + dy, 5), d)

    if ref == "J4":
        # ENG_CD_776231_B1, sheet 2, after plating
        rows = [(12, -4), (11, 0), (12, 4)]
        pitch, dia = 4, 1.75
        np = [(31.7, -10.8, 2), (33.2, 7.3, 2)]
    else:
        # JPN_CD_1376880_A, both key positions populated with holes
        rows = [(9, 0), (8, 3.5), (8, 7.5), (9, 11)]
        pitch, dia = 3, 1.3
        np = [(14.75, 6.25, 2.3), (19.75, 5.5, 3.3)]
    expected = {
        point((i - (n - 1) / 2) * pitch, v, dia) for n, v in rows for i in range(n)
    }
    mech = {point(sign * u, v, d) for u, v, d in np for sign in (-1, 1)}
    if expected - pins or mech - mounting:
        raise ValueError((ref, expected - pins, mech - mounting))
    print(ref, len(expected), "PTH", dia, "mm and", len(mech), "NPTH verified")

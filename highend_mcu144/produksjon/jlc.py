"""P19B double-sided SMD preview. Use the same component variant as the full BOM."""

import csv, math, re
from prototype import select_part
from bom import parts, excluded
from build import (
    modules,
    board,
    report,
    out,
    Path,
    run,
    read,
    source,
    xy,
    write,
    defaultdict,
)

run(
    "kicad-cli",
    "pcb",
    "export",
    "pos",
    "--format",
    "csv",
    "--units",
    "mm",
    "-o",
    out / "host.csv",
    board,
)
pos = {}
info = {}
# Corrections are for frame footprints only. Hellen CPL is already adjusted.
codes = {
    "0R": "C21189",
    "100k": "C25803",
    "100n": "C14663",
    "100p": "C14858",
    "10k": "C25804",
    "1u": "C15849",
    "4.7k": "C23162",
    "5.1k": "C23186",
    "BAT54W": "C438006",
    "BZT52C4V3": "C353520",
    "LM66100QDCKRQ1": "C5219211",
    "TPD1E05U06QDPYRQ1": "C1974916",
    "TPD4E05U06QDQARQ1": "C81353",
    "10u 50V X7R": "C77102",
    "22u 16V X7R": "C6119995",
}
manual = {
    "J1",
    "J2",
    "J3",
    "J4",
    "J5",
    "J8",
    "J9",
    "J18",
    "J19",
}
skip = {"M6_J100"}  # Molex socket excluded by design preference
host = {
    r: (s, float(x), float(y), float(a))
    for r, v, f, p, d, s, x, y, a in read(Path("Hovedkort_P19.csv"))
}
for r, v, f, x, y, a, s in read(out / "host.csv", ","):
    if r not in parts:
        continue
    l, X, Y, A = host[r]
    assert (
        math.dist((float(x), -float(y)), (X, Y)) < 0.001
        and (float(a) - A) % 360 == 0
        and s == ("bottom" if l == "B.Cu" else "top")
    ), r
    val, fp, p = parts[r]
    assert f == fp.split(":")[-1], r
    if not p and r not in manual:
        p = ({"0R": "C17477", "4.7k": "C17673"} if "0805" in f else codes).get(val, "")
    corr = 0
    if f.startswith(("SOIC", "DASH_DDA8")):
        corr = 270
    if f.startswith("SOT-23"):
        corr = 180
    if f in ("DASH_C0603V", "DASH_C1206V", "DASH_C1210V"):
        corr = 90
    if f == "DASH_SMA_V":
        corr = 270
    pos[r] = (X, Y, s.title(), (A + corr) % 360)
    info[r] = (val, f, p)
known = {
    r: (s, float(x), float(y), float(a), float(b))
    for r, _, _, v, f, p, s, x, y, a, b in read(Path("Hellen_P14.csv"))
}
for m, (n, v, u, w, deg) in modules.items():
    for ref, x, y, side, rot, *_ in read(source(m, "-CPL.csv"), ","):
        r = m + "_" + ref
        if r not in parts:
            continue
        x, y = xy(m, float(x.replace("mm", "")), float(y.replace("mm", "")))
        s, X, Y, A, B = known[r]
        assert (
            s == side
            and math.dist((x, -y), (X, Y)) < 0.002
            and (A - float(rot)) % 360 == 0
            and B == deg
        ), r
        assert r not in pos
        pos[r] = (x, -y, s, (A + B) % 360)
        info[r] = parts[r]
assert parts.keys() == pos.keys(), parts.keys() - pos.keys()


info = {r: select_part(r, *part) for r, part in info.items()}
assert all(info[r][2] for r in info if r not in manual | skip)
assert len(manual) == 9


def emit(name, rows):
    with (report / ("AdaptiveEFI_P19B_R4_" + name + ".csv")).open(
        "w", newline="", encoding="utf-8"
    ) as f:
        csv.writer(f).writerows(rows)


groups = defaultdict(list)
cpl = []
review = []
for r, (x, y, s, a) in sorted(pos.items()):
    v, f, p = info[r]
    assert 0 < x < 178 and 0 < y < 139 and s in ["Top", "Bottom"] and a % 90 == 0, r
    if r in manual or r in skip:
        review.append([r, v, f, p, "Omit Molex" if r in skip else "Manual THT"])
        continue
    if r == "M6_U107":
        assert s == "Top" and (x, y, a) == (80.4, 29.8, 90)
        review.append(
            [r, v, f, p, "HH replaces HB - verify ID 0xB3 and baro reading on bench"]
        )
    if r in ("U801", "U802"):
        review.append([r, v, f, p, "Prototype only - non-Q1 DBV, not DCK"])
    groups[v, f, p].append(r)
    cpl.append([r, f"{x:.6f}mm", f"{139-y:.6f}mm", s, int(a)])
emit(
    "JLC_BOM",
    [
        ["Comment", "Designator", "Footprint", "LCSC Part #"],
        *[[v, ", ".join(rs), f, p] for (v, f, p), rs in sorted(groups.items())],
    ],
)
emit("JLC_CPL", [["Designator", "Mid X", "Mid Y", "Layer", "Rotation"], *cpl])
emit(
    "Review",
    [
        ["Designator", "Value", "Footprint", "LCSC Part #", "Action"],
        *review,
        *[[r, v, f, p, n] for r, v, f, p, n in excluded],
    ],
)
refs = [
    d.strip()
    for row in read(report / "AdaptiveEFI_P19B_R4_JLC_BOM.csv", ",")
    for d in row[1].split(",")
]
placements = read(report / "AdaptiveEFI_P19B_R4_JLC_CPL.csv", ",")
assert len(set(refs)) == len(refs) == len(placements) == 718
assert sorted(refs) == sorted(row[0] for row in placements)
assert not set(refs).intersection(row[0] for row in excluded)
print(
    len(groups),
    "groups",
    len(cpl),
    "placements",
    sum(i[3] == "Top" for i in cpl),
    "top",
    sum(i[3] == "Bottom" for i in cpl),
    "bottom",
)

# Read back the actual placement file relative to the lower-left board corner.
# Check mask geometry on the placement side. Symmetry is not a polarity test.
from gerbonara import GerberFile
from gerbonara.utils import MM

checks = []
for side, l in [("Top", "GTS"), ("Bottom", "GBS")]:
    g = GerberFile.open(out / "cam" / ("P19." + l))
    centers = [
        tuple((a + b) / 2 for a, b in zip(*o.bounding_box(MM)))
        for o in g.objects
        if o.polarity_dark
    ]
    for r, x, y, s, a in placements:
        if s != side:
            continue
        x = float(x[:-2])
        y = float(y[:-2]) - 139
        v, f, p = info[r]
        c = sorted(
            (math.dist((x, y), pt), pt)
            for pt in centers
            if abs(pt[0] - x) < 12 and abs(pt[1] - y) < 12
        )[:170]

        def hit(dx, dy):
            return any(math.dist((x + dx, y + dy), pt) < 0.025 for _, pt in c)

        pair = [
            math.degrees(math.atan2(j - y, i - x)) % 180
            for d, (i, j) in c
            if d > 0.1 and hit(x - i, y - j)
        ]
        method = "Opposed mask openings"
        if f == "SOT-23":
            angle = math.radians(int(a))
            assert any(
                all(
                    hit(
                        u * math.cos(angle) - w * math.sin(angle),
                        u * math.sin(angle) + w * math.cos(angle),
                    )
                    for u, w in [(-t, 0), (t, -0.95), (t, 0.95)]
                )
                for t in (0.9375, 1, 1.175)
            ), r
            method = "SOT-23 triangle and rotation"
        elif f == "DPAK":
            assert int(a) == 270 and all(
                hit(*point) for point in [(0, 0), (-2, 3), (2, 3)]
            ), r
            method = "WBO tab and two leads"
        elif r == "J7":
            assert all(
                hit(dx, -3.67)
                for dx in [-1.75, -1.25, -0.75, -0.25, 0.25, 0.75, 1.25, 1.75]
            )
            method = "USB signal row"
        else:
            assert pair, r
            if (
                re.match("^([RC][0-9]|[RC]_|DASH_[CR]|Fuse_|L_|LED|SOD|SMA|SMB|SMC)", f)
                and f != "R0603-4"
            ):
                assert abs((pair[0] - int(a) + 90) % 180 - 90) < 2, r
                method = "Mask pair and axis"
        checks.append([r, s, f, v, p, a, method])
assert len(checks) == len(placements)
emit(
    "Mask_check",
    [
        ["Ref", "Side", "Footprint", "Value", "Part", "Rotation", "Geometry test"],
        *checks,
    ],
)

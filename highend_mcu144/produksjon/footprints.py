"""KiCad 10 pcbnew. Compare electrical pad geometry after undoing footprint placement."""

from pathlib import Path
import csv, collections, pcbnew as p, sys, os

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
board = p.LoadBoard(str(Path("highend_mcu144.kicad_pcb").resolve()))


def pads(f):
    if f.IsFlipped():
        f.Flip(f.GetPosition(), p.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(0)
    f.SetPosition(p.VECTOR2I(0, 0))
    a = []
    for t in f.Pads():
        x, y = p.ToMM(t.GetPosition())
        w, h = p.ToMM(t.GetSize())
        dx, dy = p.ToMM(t.GetDrillSize())
        if round(t.GetOrientationDegrees()) % 180:
            w, h = h, w
            dx, dy = dy, dx
        a.append(
            (
                t.GetNumber(),
                *(round(i, 3) for i in [x, y, dx, dy, w, h]),
                t.GetShape(),
                t.GetLayerSet().FmtHex(),
            )
        )
    return sorted(a)


data = []
for f in board.GetFootprints():
    ref = f.GetReference()
    fid = f.GetFPID()
    lib = str(fid.GetLibNickname())
    name = str(fid.GetLibItemName())
    if lib in ["HighEnd_Connector", "hellen-one-common"]:
        path = Path("local.pretty")
    elif lib.startswith("hellen-one-"):
        path = next(Path("modules").glob(name + "/*/" + name + ".kicad_mod")).parent
    else:
        path = Path(
            os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
        ) / (lib + ".pretty")
    a = pads(f)
    g = (
        p.FootprintLoad(str(path.resolve()), name)
        if (path / (name + ".kicad_mod")).exists()
        else None
    )
    b = pads(g) if g else []
    status = (
        "same"
        if a == b
        else (
            "missing"
            if not g
            else (
                "shape/layers"
                if [t[:7] for t in a] == [t[:7] for t in b]
                else (
                    "size"
                    if [t[:5] for t in a] == [t[:5] for t in b]
                    else "position/hole"
                )
            )
        )
    )
    data.append([ref, lib + ":" + name, len(a), len(b), status])
    if status != "same" and not any(d[1] == data[-1][1] for d in data[:-1]):
        print(
            data[-1],
            list((collections.Counter(a) - collections.Counter(b)).keys())[:1],
            list((collections.Counter(b) - collections.Counter(a)).keys())[:1],
        )
with (out / "Footprint-check.csv").open("w") as h:
    csv.writer(h).writerows(
        [
            ["Reference", "Library", "PCB pads", "Library pads", "Comparison"],
            *sorted(data),
        ]
    )
print(len(data), collections.Counter(d[-1] for d in data))

import pcbnew as p, os, json

b = p.LoadBoard(os.path.abspath("highend_mcu144.kicad_pcb"))
a = []
for f in b.GetFootprints():
    for t in f.Pads():
        x, y = p.ToMM(t.GetPosition())
        ls = [
            i
            for i, l in enumerate(["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"])
            if t.IsOnLayer(b.GetLayerID(l))
        ]
        a.append([f.GetReference(), t.GetNumber(), t.GetNetname(), ls, x, y])
json.dump(a, open(out / "pads.json", "w"))
z = []
for m in b.Zones():
    if m.GetNetname() != "GND" or m.GetIsRuleArea():
        continue
    l = m.GetLayer()
    q = m.GetFilledPolysList(l)
    for j in range(q.OutlineCount()):
        z.append([b.GetLayerName(l), [p.ToMM(x) for x in q.COutline(j).CPoints()]])
json.dump(z, open(out / "zones.json", "w"))

if len(data) != 292 or any(i[-1] != "same" for i in data):
    raise ValueError("Footprint comparison failed")

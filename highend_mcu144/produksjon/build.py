"""Build the P19 prototype CAM set. Run from highend_mcu144/. No order submission."""

import csv, hashlib, json, math, re, shutil, subprocess, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from gerbonara import GerberFile
from gerbonara.cam import FileSettings
from gerbonara.utils import MM

board = Path("highend_mcu144.kicad_pcb")
out = Path(sys.argv[1]).resolve()
src = Path(sys.argv[2]).resolve() / "modules"
frame = out / "frame"
cam = out / "cam"
for p in (frame, cam, out / "results"):
    p.mkdir(parents=True, exist_ok=True)
report = out / "results"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if sha(board) != "50015322a08285f2914a51ed8581164383e67700d3eb19769729c5f37d61e41d":
    raise SystemExit(
        "Review module registration, variant and release checks for the new PCB first"
    )


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


def read(p, sep=";"):
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.reader(f, delimiter=sep))[1:]


def write(name, rows):
    with (report / name).open("w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(rows)


modules = {
    "M6": ("mega-mcu144", "0.7", 68, 64, 0),
    "M1": ("power_12and5V", "0.3", 132.4, 75, 90),
    "M7": ("can", "0.1", 29, 73, 0),
    "M11": ("wbo", "0.5", 43, 75, 180),
    "M12": ("wbo", "0.5", 43, 92, 180),
    "M21": ("vr-max9924", "0.1", 55, 107, 90),
    "M22": ("vr-max9924", "0.1", 67, 107, 90),
    "M23": ("knock", "0.2", 74.6, 107, 90),
    "M24": ("knock", "0.2", 79.2, 107, 90),
}
hashes = {
    Path(f).name: h
    for h, f in (l.split() for l in open("kontroll/kilder.sha256") if l.strip())
}


def source(r, suffix):
    n, v, *_ = modules[r]
    p = src / n / v / (n + suffix)
    if sha(p) != hashes.get(p.name):
        raise ValueError("Module mismatch " + str(p))
    return p


def xy(r, x, y):
    _, _, u, v, deg = modules[r]
    a = math.radians(deg)
    return round(u + x * math.cos(a) - y * math.sin(a), 6), round(
        -v + x * math.sin(a) + y * math.cos(a), 6
    )


def layers():
    run(
        "kicad-cli",
        "pcb",
        "export",
        "gerbers",
        "--layers",
        "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts",
        "--check-zones",
        "--subtract-soldermask",
        "-o",
        str(frame) + "/",
        board,
    )
    run("kicad-cli", "pcb", "export", "drill", "-o", str(frame) + "/", board)
    shutil.copyfile(next(frame.glob("*.gm1")), cam / "P19.GKO")
    for l in ("GTL", "G1", "G2", "GBL", "GTO", "GBO", "GTS", "GBS"):
        g = GerberFile.open(next(frame.glob("*." + l.lower())))
        for r, (n, v, x, y, angle) in modules.items():
            if r == "M7" and l in ("G1", "G2"):
                continue
            f = GerberFile.open(source(r, "." + l))
            f.rotate(-math.radians(angle))
            f.offset(x, -y)
            g.merge(f, mode="below")
        dest = cam / ("P19." + l)
        g.save(
            dest, settings=FileSettings(unit=MM, number_format=(4, 6), zeros="leading")
        )
        dest.write_text(dest.read_text().replace("\nG75\n", "\nG75*\n"))
        final = GerberFile.open(dest)
        if not final.objects or len(final.objects) != len(g.objects):
            raise ValueError(l + " read-back mismatch")
        print(l, len(final.objects), final.bounding_box(), flush=True)


def drills():
    hits = []
    dup = []
    for r in ["frame", *modules]:
        f = next(frame.glob("*.drl")) if r == "frame" else source(r, ".DRL")
        tools = {}
        factor = 1 if r == "frame" else 0.00254
        for l in f.read_text().splitlines():
            if l.startswith(";") and ("TYPE=" in l or "AperFunction" in l):
                plated = "NON" not in l.upper()
            if l.startswith("T"):
                key = int(re.match("T([0-9]+)", l)[1])
                if "C" in l:
                    tools[key] = (
                        round(
                            float(l.split("C")[-1]) * (1 if r == "frame" else 25.4), 6
                        ),
                        plated,
                    )
            if not l.startswith(("X", "Y")):
                continue
            d, b = tools[key]
            ps = []
            for seg in l.split("G85"):
                for t, z in re.findall("([XY])([0-9.-]+)", seg):
                    if t == "X":
                        x = float(z) * factor
                    else:
                        y = float(z) * factor
                ps.append((x, y) if r == "frame" else xy(r, x, y))
            for old, w, v, pos in hits:
                if math.dist(ps[0], pos[0]) < 0.01:
                    assert len(pos) == len(ps) == 1 and b == v and abs(d - w) < 0.01
                    dup.append((old, r, *pos[0], w, d))
                    break
            else:
                hits.append((r, d, b, ps))
    assert len(dup) == 176 and len(hits) == 1975, (len(dup), len(hits))
    write(
        "Drill-duplicates.csv",
        [["Kept", "Omitted", "X", "Y", "Kept diameter", "Other diameter"], *dup],
    )
    for b, label, num in [(True, "PTH", 1942), (False, "NPTH", 33)]:
        grouped = defaultdict(list)
        for r, d, v, p in hits:
            if v == b:
                grouped[d].append(p)
        assert sum(map(len, grouped.values())) == num
        tools = sorted(grouped)
        lines = (
            ["M48", ";TYPE=" + ("PLATED" if b else "NON_PLATED"), "METRIC"]
            + [f"T{i:02d}C{w:.6f}" for i, w in enumerate(tools, 1)]
            + ["%", "G90", "G05"]
        )
        for i, w in enumerate(tools, 1):
            lines.append(f"T{i:02d}")
            for pts in grouped[w]:
                lines.append("G85".join(f"X{x:.6f}Y{y:.6f}" for x, y in pts))
                if len(pts) > 1:
                    lines.append("G05")
        (cam / f"P19-{label}.drl").write_text("\n".join(lines + ["M30", ""]))


if __name__ == "__main__":
    layers()
    drills()

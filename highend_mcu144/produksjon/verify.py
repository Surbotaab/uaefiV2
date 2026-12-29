import sys
import shapely as s, networkx as nx, collections, json, math, re, pickle
from shapely.affinity import scale, rotate
from pathlib import Path
from gerbonara import GerberFile
from gerbonara.utils import MM
from itertools import groupby

layers = ["GTL", "G1", "G2", "GBL"]
base = Path(sys.argv[1])
cam = base / "cam"


def shape(p):
    t = type(p).__name__
    if t == "Circle":
        return s.Point(p.x, p.y).buffer(p.r, quad_segs=24)
    if t == "Line":
        return s.LineString([(p.x1, p.y1), (p.x2, p.y2)]).buffer(
            p.width / 2, quad_segs=24
        )
    if t == "Rectangle":
        return rotate(
            s.box(p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2),
            -p.rotation,
            use_radians=True,
        )
    if t == "ArcPoly":
        return s.Polygon(p.approximate_arcs(0.001).outline).buffer(0)
    raise Exception(t)


H = []
for f in sorted(cam.glob("*.drl")):
    tools = {}
    for l in f.read_text().splitlines():
        if l.startswith("T"):
            k = int(re.match("T([0-9]+)", l)[1])
            if "C" in l:
                tools[k] = float(l.split("C")[-1])
        if not l.startswith("X"):
            continue
        pts = [
            (float(x), -float(y)) for x, y in re.findall(r"X([-.0-9]+)Y([-.0-9]+)", l)
        ]
        H.append(
            (
                s.Point(pts[0]) if len(pts) == 1 else s.LineString(pts),
                tools[k],
                f.name == "P19-PTH.drl",
            )
        )
idx = s.STRtree([p for p, w, b in H])
keep = []
pairs = []
for i, (p, d, b) in enumerate(H):
    dup = False
    for j in idx.query(p, predicate="dwithin", distance=d / 2 + 3):
        if j >= i:
            continue
        u, w, v = H[j]
        dist = p.distance(u)
        if dist < 0.01 and b == v and abs(d - w) < 0.01:
            dup = True
            continue
        if dist - (d + w) / 2 < 0.2:
            pairs.append((p.wkt, u.wkt))
    if not dup:
        keep.append((p, d, b))
print(len(H), len(keep), len(pairs), flush=True)
hole = [p.buffer(d / 2, quad_segs=24) for p, d, b in keep]
mask = s.union_all(hole)
assert len(keep) == len(H) == 1975 and not pairs
assert sum(int(t[2]) for t in keep) == 1942
polys = {}
for l in layers:
    f = cam / ("P19." + l)
    g = GerberFile.open(f)
    z = s.Polygon()
    for pol, pp in groupby(
        (p for o in g.objects for p in o.to_primitives(MM)), lambda p: p.polarity_dark
    ):
        a = s.union_all([shape(p) for p in pp], grid_size=0.00001)
        z = z.union(a) if pol else z.difference(a)
    c = scale(z, 1, -1, origin=(0, 0)).difference(mask)
    print(l, round(c.area, 3), flush=True)
    polys[l] = c
C = collections.Counter
G = nx.Graph()
trees = {}
piece = {}
via = {}
for l in layers:
    ps = [p for p in s.get_parts(polys[l]) if p.area > 1.0e-7]
    piece[l] = ps
    t = trees[l] = s.STRtree(ps)
    for i, p in enumerate(ps):
        G.add_node((l, i))
    for j, (p, d, b) in enumerate(keep):
        if not b:
            continue
        for i in t.query(hole[j], predicate="dwithin", distance=0.0001):
            G.add_edge((l, i), j)
        via[j] = (round(p.centroid.x, 4), round(p.centroid.y, 4))


def ref(x, y, l):
    p = s.Point(x, y)
    j = trees[l].nearest(p)
    return (l, j)


def near(x, y):
    return min(via, key=lambda i: math.dist((x, y), via[i]))


g = near(141.5, 41)
a = near(60, 129)
bridge = near(75.53, 27.457)
G0 = G.copy()
G0.remove_node(bridge)
print("Alternative path?", nx.has_path(G0, a, g))


def groups(g):
    return {i: j for j, k in enumerate(nx.connected_components(g)) for i in k}


conn = groups(G)
iso = groups(G0)
P = json.load(open(base / "pads.json"))
for tag, c in [("all", conn), ("isolated", iso)]:
    d = collections.defaultdict(set)
    e = collections.defaultdict(set)
    for r, k, n, ls, x, y in P:
        if not n or n.startswith("unconnected"):
            continue
        for j in ([near(x, y)] if len(ls) == 4 else [ref(x, y, layers[i]) for i in ls]):
            d[n].add(c.get(j))
            e[c.get(j)].add(n)
            if n in ("GND", "GNDA") and c[j] != c[a if n == "GNDA" else g]:
                raise ValueError((r, k, n, x, y))
    print(
        tag,
        "nets",
        len(d),
        "split",
        [(n, len(ids)) for n, ids in d.items() if len(ids) > 1][:12],
        "cross",
        [sorted(v) for v in e.values() if len(v) > 1][:8],
        flush=True,
    )
    assert len(d) == 286 and all(
        len(ids) == 1 and None not in ids for ids in d.values()
    )
    expected = [["GND", "WBO1_SEL1"], ["WBO2_3V3", "WBO2_SEL2"]]
    if tag == "all":
        expected[0].insert(1, "GNDA")
    assert sorted(sorted(v) for v in e.values() if len(v) > 1) == expected
print("orphans", [(via[j], G.degree(j)) for j in via if G.degree(j) < 2][:10])
q = C()
bad = []
for l0, z in json.load(open(base / "zones.json")):
    l = {"F.Cu": "GTL", "B.Cu": "GBL", "In1.Cu": "G1", "In2.Cu": "G2"}[l0]
    p = s.Polygon(z).buffer(0)
    ok = any(
        iso[l, i] == iso[g] and p.intersection(piece[l][i]).area > 0
        for i in trees[l].query(p)
    )
    q[l, ok] += 1
    if not ok:
        bad.append((l, p.bounds))
print("zone", q, bad[:5], flush=True)
assert not bad and all(G.degree(j) >= 2 for j in via)
assert not nx.has_path(G0, a, g)
print("PASS: physical connectivity including ground tie and WBO jumpers")

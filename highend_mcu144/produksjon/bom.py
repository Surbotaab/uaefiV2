"""Apply the documented Premium variant to the nine pinned Hellen module BOMs."""

from build import Path, read, write, source, modules, defaultdict

parts = {}
excluded = []


def add(r, v, f, p, reason=""):
    if r in ("M11_Q601", "M12_Q601"):
        assert v == "VNP28N04-E"
        reason = "DNP - alternate heater switch, Q600 fitted"
    if reason:
        excluded.append([r, v, f, p, reason])
        return
    assert r not in parts and v and f
    parts[r] = (v, f, p)


host = read(Path("Hovedkort_P19.csv"))
assert len(host) == 279
for r, v, f, p, variant, *_ in host:
    assert variant in ("STD", "DNP")
    add(r, v, f, p, "Copper only" if v == "Pad" else "DNP" if variant == "DNP" else "")
variant = {r: (v, f, p) for r, _, _, v, f, p, *_ in read(Path("Hellen_P14.csv"))}
omit = {row[0] for row in read(Path("DNP_M6_P14.csv"))}
assert omit == {"M6_R145", "M6_R131"}
for m in modules:
    for v, refs, f, p, *_ in read(source(m, "-BOM.csv"), ","):
        for ref in refs.split(","):
            if ref.strip().startswith("M"):
                continue
            r = m + "_" + ref.strip()
            value = (v, f, p)
            if r in ("M6_R263", "M6_R264", "M6_R265"):
                assert value == ("680k", "R0402", "C163456")
                value = ("10k", "R0402", "C25744")
            if r not in omit:
                assert value == variant.pop(r), r
            add(r, *value, "DNP" if v == "DNP" or r in omit else "")
assert "M6_R143" in parts
assert all(
    parts[m + "_Q600"][2] == "C155605" and m + "_Q601" not in parts
    for m in ("M11", "M12")
)
for r, (v, f, p) in variant.items():
    assert v == "CPL uten BOM"
    add(r, v, f, p, "No upstream BOM entry - review")
groups = defaultdict(list)
for r, part in parts.items():
    groups[part].append(r)
rows = [
    [v, ", ".join(sorted(refs)), f, p, len(refs)]
    for (v, f, p), refs in sorted(groups.items())
]
header = ["Comment", "Designator", "Footprint", "LCSC Part #", "Quantity"]
write("AdaptiveEFI_P19_BOM.csv", [header, *rows])
write(
    "AdaptiveEFI_P19_Excluded.csv",
    [["Reference", "Comment", "Footprint", "LCSC Part #", "Reason"], *sorted(excluded)],
)
print(
    len(parts),
    "parts",
    len(rows),
    "groups",
    len(excluded),
    "excluded",
    sum(i[-1] for i in rows if not i[3]),
    "without supplier code",
)

"""Print every T606 scorecard and F687 number, logged against replayed, as Markdown.
Usage: python3 -I -B scripts/t1013_table.py REPO"""
import json, sys
from pathlib import Path

repo = Path(sys.argv[1])
J = [json.loads((repo / d / "t606.json").read_text())
     for d in ("results/t606", "results/t1013/replay")]


def fmt(r, key):
    return r["format"].format(r[key]) if key in r else "-"


print("| Section | Trait | Voynich | Model median | Seed low | Seed high | Distance | Result | Replayed |")
print("|---|---|---:|---:|---:|---:|---:|---|---|")
assert len(J[0]["rows"]) == len(J[1]["rows"])
for a, b in zip(J[0]["rows"], J[1]["rows"]):
    dist = f"{a['distance']:.2f}" if "distance" in a else "-"
    print(f"| {a['section']} | {a['name']} | {fmt(a, 'voynich')} | {fmt(a, 'median')} | {fmt(a, 'low')} | "
          f"{fmt(a, 'high')} | {dist} | {a['status']} | {'identical' if a == b else 'DIFFERS'} |")


def f687(j):
    R = {(r["section"], r["trait"]): r for r in j["rows"]}
    scored = [r for r in j["rows"] if not r["descriptive"] and r["status"] in ("met", "missed")]
    out = {"rows met / scored": f"{sum(r['status'] == 'met' for r in scored)} / {len(scored)}",
           "Voynich values off their reported value": str(len(j["control_failed"])),
           "seeds": f"{j['seeds'][0]}-{j['seeds'][-1]}"}
    for name, key in (("partner excess A+B", ("AB", "partner")), ("split share at 4,000 words, A", ("A", "split4000")),
                      ("sh lead-in, A", ("A", "sh")), ("sh lead-in, B", ("B", "sh")),
                      ("y-words opening lines, A", ("A", "yshare")), ("y-words opening lines, B", ("B", "yshare"))):
        r = R[key]
        out[f"{name}: model, Voynich"] = f"{fmt(r, 'median')}, {fmt(r, 'voynich')}"
    for name, key in (("same-opening, A", ("A", "open")), ("sh, A", ("A", "sh")), ("sh, A+B", ("AB", "sh")),
                      ("sh, B", ("B", "sh")), ("opening MI z, B", ("B", "mi_z")), ("opening MI z, A", ("A", "mi_z"))):
        out[f"distance: {name}"] = f"{R[key]['distance']:.2f}"
    return out


print("\n| F687 number | Logged | Replayed |\n|---|---:|---:|")
a, b = map(f687, J)
for k in a:
    print(f"| {k} | {a[k]} | {b[k]} |")

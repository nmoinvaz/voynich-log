"""Compare the T533 replay with the logged files and F602. Usage: t969_compare.py LOGGED_DIR REPLAY_DIR OUTDIR"""
import csv, hashlib, json, re, statistics, sys
from pathlib import Path

old, new, out = map(Path, sys.argv[1:4])
med = statistics.median
R = json.loads((new / "t533.json").read_text())
V, h = R["voynich"], R["chosen"]
S = {L: [R["verdict_runs"][f"{L}|{h}|{s}"] for s in range(600, 605)] for L in "BA"}
fit = {x: [R["fit"][f"B|{x}|{s}"] for s in range(480, 483)] for x in (.25, .33, .4)}

files = []
for p in sorted(old.iterdir()):
    if p.name == "plan.md": continue
    q = new / p.name
    a, b = p.read_bytes(), q.read_bytes() if q.exists() else None
    if p.suffix == ".log" and b is not None:
        same = "identical" if a == b else "same lines, other order" if sorted(a.split(b"\n")) == sorted(b.split(b"\n")) else "DIFFERS"
    else:
        same = "identical" if a == b else "DIFFERS"
    files.append((p.name, same, hashlib.sha256(a).hexdigest()[:12], hashlib.sha256(b).hexdigest()[:12] if b else "missing"))

cells = []
for name in ("t533.md", "controls.md"):
    a, b = (old / name).read_text().splitlines(), (new / name).read_text().splitlines()
    for i in range(max(len(a), len(b))):
        x, y = (z[i] if i < len(z) else "" for z in (a, b))
        num = r"[+-]?\d[\d,]*(?:\.\d+)?"
        u, v = re.findall(num, x), re.findall(num, y)
        for j in range(max(len(u), len(v))):
            c, d = (z[j] if j < len(z) else "" for z in (u, v))
            cells.append((name, i + 1, j + 1, c, d, "yes" if c == d else "NO"))

m = lambda L, f: med(f(x) for x in S[L])
miss = lambda L: ",".join(str(len(x["misses"])) for x in S[L])
lists = lambda L: " ".join("[" + ",".join(x["misses"]) + "]" for x in S[L])
types = lambda L: f"{sum('types' in x['misses'] for x in S[L])}/5"
matched = lambda L, k: f"{sum(k not in x['misses'] for x in S[L])}/5"
pct = lambda v: f"{v:.1%}"
spct = lambda v: f"{v:+.1%}"
d3 = lambda v: f"{v:+.3f}".replace("+0.", "+.")
both = lambda k: [x for L in "BA" for x in S[L]]
t530 = json.loads((new.parent / "t530/t530.json").read_text())
t525 = json.loads((new.parent / "t525/t525.json").read_text())
nums = [
    ("F602 median misses B", "1", f"{m('B', lambda x: len(x['misses'])):g}"),
    ("F602 median misses A", "2", f"{m('A', lambda x: len(x['misses'])):g}"),
    ("F602 traits matched B / A of 12", "11 / 10", f"{12 - m('B', lambda x: len(x['misses'])):g} / {12 - m('A', lambda x: len(x['misses'])):g}"),
    ("F602 B misses per seed", "1,3,1,1,1", miss("B")),
    ("F602 A misses per seed", "4,2,2,3,2", miss("A")),
    ("F602 B missed traits", "[wordmi] [wordmi,near,types] [types] [types] [types]", lists("B")),
    ("F602 A missed traits", "[edge,R,near,types] [near,types] [near,types] [wordmi,near,types] [near,types]", lists("A")),
    ("F602 drift B / A, median", "+.271 / +.226", " / ".join(d3(m(L, lambda x: x["t448"]["drift"][0])) for L in "BA")),
    ("F602 drift Voynich B / A", "+.255 / +.267", " / ".join(d3(V[L]["t448"]["drift"][0]) for L in "BA")),
    ("F602 near B, median / Voynich", "+31.4% / +29.4%", f"{spct(m('B', lambda x: x['near']))} / {spct(V['B']['near'])}"),
    ("F602 near A, median / Voynich", "+45.7% / +24.9%", f"{spct(m('A', lambda x: x['near']))} / {spct(V['A']['near'])}"),
    ("F602 edge B / A, median", "+.243 / +.124", " / ".join(d3(m(L, lambda x: x["gates"]["edge"])) for L in "BA")),
    ("F602 edge Voynich B / A", "+.250 / +.138", " / ".join(d3(V[L]["gates"]["edge"]) for L in "BA")),
    ("F602 slot-regular types B / Voynich", "50.7 / 49.6", f"{m('B', lambda x: x['slot']['typ_R']):.1f} / {V['B']['slot']['typ_R']:.1f}"),
    ("t533.md slot-regular types A / Voynich", "59.8 / 50.4", f"{m('A', lambda x: x['slot']['typ_R']):.1f} / {V['A']['slot']['typ_R']:.1f}"),
    ("F602 lowest reader", "99.43%", f"{min(x['recovered'] for x in both(0)):.2%}"),
    ("F602 types missed B / A", "4/5 / 5/5", f"{types('B')} / {types('A')}"),
    ("F602 split B, median / Voynich", "24.6% / 41.2%", f"{pct(m('B', lambda x: x['split']))} / {pct(V['B']['split'])}"),
    ("F602 split A, median / Voynich", "9.3% / 33.2%", f"{pct(m('A', lambda x: x['split']))} / {pct(V['A']['split'])}"),
    ("F602 h2 chars B, median / Voynich", "2.229 / 1.996", f"{m('B', lambda x: x['gates']['h2c']):.3f} / {V['B']['gates']['h2c']:.3f}"),
    ("F602 fit near, h .25/.33/.4", "+9.9% / +16.8% / +21.8%", " / ".join(spct(med(x["near"] for x in fit[k])) for k in fit)),
    ("F602 chosen h", "0.4", str(h)),
    ("F602 h 0 = T530 B seed 590, lines and layout", "identical", "identical" if all(R["reproduced"]["t530/B_seed590"]["same"]) else "differs"),
    ("F602 h .5 r 0 = T525 card B seed 560, lines and layout", "identical", "identical" if all(R["reproduced"]["t525/card_B_seed560"]["same"]) else "differs"),
    ("F602 shared spellings, edge edits (10 texts)", "0, 0", f"{sum(x['shared'] for x in both(0))}, {sum(x['edges_changed'] for x in both(0))}"),
    ("F602 verdict", "favored", R["verdict"]),
    ("t533.md near matched B / A", "4/5 / 0/5", f"{matched('B', 'near')} / {matched('A', 'near')}"),
    ("t533.md T530 B seeds matching types", "5/5", f"{sum(t530['runs'][f't530|B|{s}']['match']['types'] for s in range(590, 595))}/5"),
    ("t533.md median B misses, T530", "3", f"{med(sum(not v for v in t530['runs'][f't530|B|{s}']['match'].values()) for s in range(590, 595)):g}"),
    ("t533.md median B misses, T525 card h .5", "3", f"{med(len(t525['verdict_runs'][f'card|B|0.5|{s}']['misses']) for s in range(560, 565)):g}"),
]
for name, rows, head in (("cells.csv", cells, "file line position logged replayed match"), ("numbers.csv", [(a, b, c, "yes" if b == c else "NO") for a, b, c in nums], "number logged replayed match"),
                         ("files.csv", files, "file result logged_sha256 replayed_sha256")):
    with open(out / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head.split()); w.writerows(rows)
print("files", {s: sum(r[1] == s for r in files) for s in {r[1] for r in files}})
print("cells", len(cells), "mismatch", sum(c[-1] == "NO" for c in cells))
print("numbers", len(nums), "mismatch", [(a, b, c) for a, b, c in nums if b != c])

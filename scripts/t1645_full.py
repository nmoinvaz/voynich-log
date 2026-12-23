"""Compare counts_code.json with T1607's three JSON outputs. Usage: t1645_full.py <counts_code> <dir>"""
import json
import sys

mine = json.load(open(sys.argv[1]))
tdir = sys.argv[2]
ctl = json.load(open(tdir + "/control.json"))
score = json.load(open(tdir + "/score.json"))
pairs = json.load(open(tdir + "/pairs.json"))
bad, n = [], 0


def eq(name, a, b):
    global n
    n += 1
    if isinstance(a, float) or isinstance(b, float):
        if abs(a - b) > 1e-9:
            bad.append((name, a, b))
    elif a != b:
        bad.append((name, a, b))


for name, key in (("GC2a", "pairs"), ("ZL3b", "ZL_pairs")):
    for g in ("ch", "o", "t"):
        eq(f"{name} pairs {g}", sorted(map(tuple, mine[key][g])), sorted(map(tuple, pairs[name]["pairs"][g])))
    side = "GC" if name == "GC2a" else "ZL"
    eq(name + " lines", mine[side]["lines"], pairs[name]["lines"])
    eq(name + " mid", mine[side]["mid_tokens"], pairs[name]["mid_tokens"])
KEYS = (("D", "D"), ("A", "mean_a"), ("B", "mean_b"), ("strata", "strata"), ("pairs", "pairs"),
        ("ahead", "ahead"), ("q99", "q99"), ("p", "p"), ("pass", "pass"))


def row(label, m, t):
    for a, b in KEYS:
        eq(f"{label} {a}", m[a], t[b])


for g in ("ch", "o", "t"):
    row("main " + g, mine["main"][g], score["GC2a"]["all"][g])
    c, t = mine["control"][g], ctl[g]
    for a, b in (("p", "p"), ("cal_mean_D", "calibrated_D"), ("target", "target"), ("gate", "gate")):
        eq(f"control {g} {a}", c[a], t[b])
    for a, b in (("plant", "planted"), ("null", "unplanted")):
        eq(f"control {g} {a} pass", c[a]["pass"], t[b]["passes"])
        eq(f"control {g} {a} mean_D", c[a]["mean_D"], t[b]["mean_D"])
        eq(f"control {g} {a} parts", c[a]["parts"], [t[b][k] for k in ("above_q99", "two_thirds", "strata_sign")])
    for label, key in (("currier A", "Currier A"), ("currier B", "Currier B")):
        row(f"{label} {g}", dict(mine["groups"][label][g], p=score["GC2a"][key][g]["p"]), score["GC2a"][key][g])
    for k in score["GC2a"]:
        if k.startswith("hand"):
            mk = k if k != "hand ?" else "hand @"
            t = score["GC2a"][k][g]
            m = mine["groups"][mk][g]
            if t is None or m is None:
                eq(f"{k} {g} empty", m, t)
            else:
                row(f"{k} {g}", dict(m, p=t["p"]), t)
    for r, key in (("star", "with *P lines"), ("hold", "dropped words keep places"), ("bang", "! words kept as sh")):
        row(f"{r} {g}", mine["readings"][r][g], score["variants"][key][g])
print("score groups", sorted(score["GC2a"]), "mine", sorted(mine["groups"]))
print("compared", n, "differ", len(bad))
for b in bad[:40]:
    print(str(b)[:300])
print("verdict", score["verdict"], score["outcomes"])

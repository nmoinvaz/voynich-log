"""T678. Is line-final m shared by every hand? Plan: results/t678/plan.md.

Usage: t678_hands.py REPO BIBLES SCRIPTS DL OUTDIR gate|score|report [READING] [--davis] [--mutate=NAME]
READING is ZL3b or IT2a. Hand is the page's $H header, read as T668 reads it.
The statistic is T389's item 8 on a hand's own lines: t375_final_forms.side(tokens(L, "end"), Random(375), NPERM),
the centered m excess at line ends and its z against the shuffle of positions within each head.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import NormalDist

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t328_gap_junction as J  # noqa: E402
import t375_final_forms as FF  # noqa: E402
import t389_panel as panel  # noqa: E402
import t668_hands as H668  # noqa: E402
from t374_end_knows import tokens  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
PLANT, FRESH, GATE_HITS, GATE_P, SEED, MIN_LINES = .071, 20, 16, .01, 678, 50
ZCUT, ZLOW = NormalDist().inv_cdf(1 - GATE_P), NormalDist().inv_cdf(.95)
BOOT, BOOT_PERM = 200, 20
READINGS = ("ZL3b", "IT2a")
HANDS = ("1", "2", "3", "5", "A-1")


def side(T, seed=375, nperm=None):
    S = FF.side(T, Random(seed), FF.NPERM if nperm is None else nperm)
    return S["ex"]["line"][0].get("m", 0.0), S["z"]["line"].get("m", 0.0), S["ex"]["line"][1]


def page_info(path, variant=""):
    hdr = H668.pos.study.roles.headers(path)
    return {pg: (H668.davis(pg, v.get("H")) if variant == "davis" else v.get("H"), v.get("L")) for pg, v in hdr.items()}


def split(L, info):
    by = defaultdict(list)
    for line in L:
        hand, lang = info.get(line[1], (None, None))
        if hand is None:
            continue
        if MUTATE == "hands":
            hand = "1"
        by[hand].append(line)
        if lang == "A" and hand != "1":
            by["A-1"].append(line)
    return by


def plant(T, rng):
    c, n = FF.model(T)
    k = FF.excess(T, "line", c, n, sorted({g for _, g, _ in T}))[1]
    goal = round(PLANT * k) + (1 if MUTATE == "plant" else 0)
    free = [i for i, (h, g, p) in enumerate(T) if p == "line" and n[h] and g != "m"]
    if len(free) < goal:
        return T, k, False
    out = list(T)
    for i in rng.sample(free, goal):
        out[i] = (T[i][0], "m", "line")
    return out, k, True


def fixture():
    toy_tokens = [(h, g, p) for h in ("aa", "ab", "ac", "ad") for g, p in
                  (("m", "line"), ("r", "in"), ("l", "in"), ("y", "line"), ("r", "line"), ("l", "line"), ("r", "line"), ("y", "in"))]
    out, k, ok = plant(toy_tokens, Random(1))
    G = sorted({g for _, g, _ in toy_tokens})
    c, n = FF.model(toy_tokens)
    before = FF.excess(toy_tokens, "line", c, n, G)[0]["m"]
    after = FF.excess(out, "line", c, n, G)[0]["m"]
    c2, n2 = FF.model(out)
    if not ok or c2 != c or n2 != n or not math.isclose(after - before, round(PLANT * k) / k, abs_tol=1e-12):
        raise ValueError("plant fixture differs")
    if sum(p == "in" for *_, p in out) != sum(p == "in" for *_, p in toy_tokens) or [t[0] for t in out] != [t[0] for t in toy_tokens]:
        raise ValueError("plant moved a head or a position")
    L = [("A", "f1r", [("a",)], [False], True, False), ("A", "f2r", [("a",)], [False], True, False),
         ("B", "f3r", [("a",)], [False], True, False), ("A", "f4r", [("a",)], [False], True, False),
         ("B", "f5r", [("a",)], [False], True, False)]
    info = {"f1r": ("1", "A"), "f2r": ("3", "A"), "f3r": ("2", "B"), "f4r": (None, "A"), "f5r": ("2", "B")}
    by = split(L, info)
    if sorted(by) != ["1", "2", "3", "A-1"] or len(by["2"]) != 2 or [x[1] for x in by["A-1"]] != ["f2r"]:
        raise ValueError("hand split fixture differs")
    if H668.davis("f85r2", "2") != "4" or H668.davis("f85r1", "2") != "2":
        raise ValueError("Davis fixture differs")
    toy = [("aa", g, p) for g, p in (("m", "line"), ("r", "in"), ("m", "gap"), ("l", "in"), ("y", "line"))] * 3
    toy = [(h, g, p) for h in ("aa", "ab", "ac") for _, g, p in toy[:5]]
    ex, z, k = side(toy, nperm=40)
    direct = FF.side(toy, Random(375), 40)
    if not (ex == direct["ex"]["line"][0]["m"] and z == direct["z"]["line"]["m"] and k == direct["ex"]["line"][1]):
        raise ValueError("side wrapper differs from T375's function")


def load(path, repo, variant):
    L = J.lines(path)
    return split(L, page_info(path, variant))


def gate_group(name, lines):
    T = tokens(lines, "end")
    rng = Random(SEED)
    res = dict(lines=len(lines), tokens=len(T))
    if len(lines) < MIN_LINES:
        return dict(res, testable=False, skipped=True)
    done = found = false = 0
    excess, zs = [], []
    for i in range(FRESH):
        S = FF.shuffled(T, rng)
        _, z0, _ = side(S, 6780 + i)
        false += z0 >= ZCUT
        P, k, ok = plant(S, rng)
        done += ok
        if ok:
            ex, z, _ = side(P, 6780 + i)
            found += z >= ZCUT
            excess.append(ex)
            zs.append(z)
    res.update(line_tokens=k, planted=round(PLANT * k), completed=done, detected=found, false=false,
               mean_excess=sum(excess) / len(excess) if excess else None, min_z=min(zs) if zs else None,
               median_z=sorted(zs)[len(zs) // 2] if zs else None, testable=found >= GATE_HITS)
    return res


def tag_of(name, variant):
    return f"{name}{'_' + variant if variant else ''}"


def run_gate(repo, dl, out, name, variant):
    fixture()
    path = repo / f"voynich_20261028/data/{name}-n.txt"
    by = load(path, repo, variant)
    res = dict(reading=name, variant=variant, plant=PLANT, groups={})
    for g in sorted(by):
        res["groups"][g] = gate_group(g, by[g])
        v = res["groups"][g]
        print(tag_of(name, variant), g, v.get("detected"), v["testable"], flush=True)
    (out / f"gate_{tag_of(name, variant)}.json").write_text(json.dumps(res, indent=1))


def call(rows):
    ok = {g: r for g, r in rows.items() if r["testable"]}
    if len(ok) < 2:
        return "untestable"
    low = [g for g, r in ok.items() if r["z"] >= ZCUT]
    if len(low) == len(ok):
        return "shared"
    if len(low) == 1 and all(r["z"] <= ZLOW for g, r in ok.items() if g != low[0]):
        return "one hand's"
    return "mixed"


def bootstrap(lines):
    pages = defaultdict(list)
    for line in lines:
        pages[line[1]].append(line)
    keys = sorted(pages)
    rng = Random(SEED)
    vals = []
    for _ in range(BOOT):
        pick = [rng.choice(keys) for _ in keys]
        vals.append(side(tokens([l for pg in pick for l in pages[pg]], "end"), 375, BOOT_PERM)[0])
    vals.sort()
    return vals[int(.025 * BOOT)], vals[int(.975 * BOOT) - 1]


def run_score(repo, dl, out, name, variant):
    tag = tag_of(name, variant)
    gate = json.loads((out / f"gate_{tag}.json").read_text())
    path = repo / f"voynich_20261028/data/{name}-n.txt"
    by = load(path, repo, variant)
    if name == "ZL3b" and not variant:
        L = J.lines(path)
        top = panel.item8(dict(L=L))["res"]["top"][0]
        ex, z, k = side(tokens(L, "end"))
        if top[0] != "m" or (round(ex, 3), round(z, 1)) != (.142, 36.2) or abs(top[1] - ex) > 1e-12:
            raise ValueError(f"pooled ZL differs from F391 and the panel: {ex} {z} {top}")
    rows = {}
    for g, gg in gate["groups"].items():
        ex, z, k = side(tokens(by[g], "end"))
        row = dict(testable=gg["testable"], lines=gg["lines"], line_tokens=k, excess=ex, z=z,
                   p=math.erfc(z / math.sqrt(2)) / 2)
        if gg["lines"] >= MIN_LINES:
            row["ci"] = bootstrap(by[g])
        rows[g] = row
    (out / f"score_{tag}.json").write_text(json.dumps(dict(verdict=call(rows), groups=rows), indent=1))
    print(tag, call(rows), flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def fmt(x, spec):
    return "—" if x is None else format(x, spec)


def run_report(out):
    tags = [t for t in ("ZL3b", "IT2a", "ZL3b_davis") if (out / f"gate_{t}.json").exists()]
    scores = {t: json.loads((out / f"score_{t}.json").read_text()) for t in tags if (out / f"score_{t}.json").exists()}
    md = ["# T678 · Is line-final m shared by every hand?\n",
          f"ZL3b verdict: **{scores['ZL3b']['verdict'] if 'ZL3b' in scores else 'not scored'}**.\n"]
    for t in tags:
        gate = json.loads((out / f"gate_{t}.json").read_text())
        md.append(f"## {t}: lines per hand and power gate (+{PLANT} planted)\n")
        md += table("Hand|Lines|Line tokens|Planted|Completed|Detected|False|Median z|Gate".split("|"),
                    [(g, v["lines"], v.get("line_tokens", "—"), v.get("planted", "—"), v.get("completed", "—"),
                      v.get("detected", "—"), v.get("false", "—"), fmt(v.get("median_z"), ".1f"),
                      "testable" if v["testable"] else "untestable") for g, v in gate["groups"].items()])
        if t in scores:
            s = scores[t]
            md.append(f"\n### {t}: m excess at line ends (verdict **{s['verdict']}**)\n")
            md += table("Hand|Gate|Line tokens|Excess|Page-bootstrap 95%|z|p".split("|"),
                        [(g, "testable" if v["testable"] else "untestable", v["line_tokens"], f"{v['excess']:+.3f}",
                          f"{v['ci'][0]:+.3f} to {v['ci'][1]:+.3f}" if "ci" in v else "—", f"{v['z']:.1f}",
                          f"{v['p']:.1e}") for g, v in s["groups"].items()])
        md.append("")
    md += ["## Notes\n",
           f"- Statistic: T389's item 8 core, `t375_final_forms.side` on the hand's tokens, Random(375), {500} shuffles. p is one-sided from z (normal): p < .01 is z >= {ZCUT:.3f}, p > .05 is z <= {ZLOW:.3f}.",
           "- Pooled ZL3b reproduces +.142 and z 36.2, and the panel's own `item8` returns the same m excess.",
           f"- The bootstrap resamples pages {BOOT} times and centers each resample on a {BOOT_PERM}-draw shuffle mean. It is descriptive.",
           "- Currier A without hand 1 (`A-1`) is the A pages whose hand is not 1.\n"]
    (out / "t678.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rest = [a for a in ARGS[7:] if not a.startswith("--")]
    variant = "davis" if "--davis" in ARGS else ""
    if ARGS[6] == "report":
        run_report(out)
    else:
        {"gate": run_gate, "score": run_score}[ARGS[6]](repo, dl, out, rest[0], variant)

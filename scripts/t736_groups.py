"""T736. Is the restart tie after a plant stem shared by every hand and section? Plan: results/t736/plan.md.

Usage: t736_groups.py REPO BIBLES SCRIPTS DL OUTDIR inventory|fixture|gate|score|report [READING] [--mutate=NAME]
READING is ZL3b or IT2a. Pairs, statistic, null and gate are T721's, split by the page's hand ($H of the reading), section ($I of ZL3b)
and Currier language ($L of the reading).
"""
import json
import re
import sys
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
from t459_hands import page_info  # noqa: E402
sys.argv = ARGS

B, G = T.B, T.G
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, RATIO, LEVEL = 736, T.TRIALS, 1.37, .05
HITS = 15 if MUTATE == "cut" else 16
FLOOR = 20
FAMILIES = ("hand", "section", "currier")
READINGS = ("ZL3b", "IT2a")
ATTR = {"hand": "hand", "section": "section", "currier": "language"}


def attrs(dl, name):
    own, zl = page_info(dl / "ivtff" / f"{name}-n.txt"), page_info(dl / "ivtff/ZL3b-n.txt")
    return {p: dict(hand=v["hand"], language=v["language"], section=zl.get(p, {}).get("section")) for p, v in own.items()}


def split(rows, info):
    """{family: {group: [rows]}}. Pages with no value for a family are left out of it."""
    out = {f: {} for f in FAMILIES}
    for r in rows:
        a = info.get(r[0])
        if a is None:
            raise ValueError(f"page {r[0]} has no header")
        hand = "1" if MUTATE == "groups" else a["hand"]
        for fam, g in (("hand", hand), ("section", a["section"]), ("currier", a["language"])):
            if g is not None:
                out[fam].setdefault(g, []).append(r)
    return out


def verdict_of(groups):
    """Per family: groups is {name: (testable, p)}."""
    ok = {k: v for k, v in groups.items() if v[0]}
    if len(ok) < 2:
        return "untestable"
    hits = [k for k, v in ok.items() if v[1] < LEVEL]
    if len(hits) == len(ok):
        return "shared"
    if len(hits) == 1:
        return "one group's"
    return "mixed"


def overall(fams):
    vs = {fams[f] for f in ("hand", "section")}
    return vs.pop() if len(vs) == 1 else "mixed"


def fixture():
    T.fixture()
    if HITS != 16:
        raise ValueError("gate threshold fixture differs")
    rows = [("f1r", "y", "o"), ("f2r", "d", "q"), ("f3r", "s", "q"), ("f4r", "q", "o"), ("f1r", "o", "q")]
    info = {"f1r": dict(hand="1", language="A", section="H"), "f2r": dict(hand="2", language="B", section="B"),
            "f3r": dict(hand="2", language=None, section="H"), "f4r": dict(hand=None, language="A", section="S")}
    s = split(rows, info)
    want = {"hand": {"1": 2, "2": 2}, "section": {"H": 3, "B": 1, "S": 1}, "currier": {"A": 3, "B": 1}}
    if {f: {g: len(v) for g, v in d.items()} for f, d in s.items()} != want:
        raise ValueError(f"grouping fixture differs: {s}")
    cases = [({"a": (True, .01), "b": (True, .04)}, "shared"), ({"a": (True, .01), "b": (True, .05)}, "one group's"),
             ({"a": (True, .3), "b": (True, .2)}, "mixed"), ({"a": (True, .01), "b": (False, .0), "c": (True, .2)}, "one group's"),
             ({"a": (True, .01), "b": (False, .5)}, "untestable"), ({"a": (True, .01), "b": (True, .01), "c": (True, .5)}, "mixed"),
             ({"a": (True, .01), "b": (True, .04), "c": (False, .9)}, "shared")]
    got = [verdict_of(c) for c, _ in cases]
    if got != [w for _, w in cases]:
        raise ValueError(f"verdict fixture differs: {got}")
    if overall({"hand": "shared", "section": "shared"}) != "shared" or overall({"hand": "shared", "section": "mixed"}) != "mixed":
        raise ValueError("overall fixture differs")


def reading_groups(dl, name):
    rows = T.reading_rows(dl, name)[0]
    return rows, split(rows, attrs(dl, name))


def run_inventory(dl, out):
    md = []
    for name in READINGS:
        rows, s = reading_groups(dl, name)
        md += [f"## {name}: {len(rows)} post-stem pairs on {len({r[0] for r in rows})} pages\n", "| Family | Group | Pairs | Pages | Gated (floor 20) |", "|---|---|---:|---:|---|"]
        for fam in FAMILIES:
            for g, v in sorted(s[fam].items()):
                md.append(f"| {fam} | {g} | {len(v)} | {len({r[0] for r in v})} | {'yes' if len(v) >= FLOOR else 'no'} |")
        md.append("")
    (out / "inventory.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def gate_one(rows, key):
    by = B.strata(rows)
    rng = Random(SEED)
    null, e, mean, sd = T.null_check(by, rng)
    target = int(e * RATIO + .5)
    n = sum(len(a) for a, _ in by.values())
    cut = next((x for x in range(n + 1) if B.T.tail(null, x) < LEVEL), None)
    fresh = [B.exchanged(by, rng) for _ in range(TRIALS)]
    false = sum(B.T.tail(null, B.total(f)) < LEVEL for f in fresh)
    done = found = 0
    for f in fresh:
        text, ok = G.plant(f, target, rng)
        B.check_plant(f, text)
        done += ok
        found += bool(ok and B.T.tail(null, B.total(text)) < LEVEL)
    return dict(group=key, pairs=n, pages=len(by), expected=e, null_sd=sd, target=target, cut=cut, completed=done, detected=found, false=false,
                testable=found >= HITS)


def run_gate(dl, out, name):
    _, s = reading_groups(dl, name)
    res = []
    for fam in FAMILIES:
        for g, v in sorted(s[fam].items()):
            if len(v) < FLOOR:
                res.append(dict(group=f"{fam}|{g}", pairs=len(v), pages=len({r[0] for r in v}), testable=False, floor=True))
            else:
                res.append(gate_one(v, f"{fam}|{g}"))
            print(res[-1], flush=True)
    (out / f"gate_{name}.json").write_text(json.dumps(res, indent=1))


def stat(rows, full=True):
    by = B.strata(rows)
    o, e = B.total(by), sum(B.expected(by))
    p = lo = hi = None
    if full:
        null = B.null_of(by, Random(SEED))
        p, (lo, hi) = B.T.tail(null, o), T.bootstrap(by, SEED)
    tab = T.pair_tab(by, T.SEVEN)
    same = T.pair_tab(by, [(c, c) for c in T.CODES])
    return dict(n=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=p, lo=lo, hi=hi,
                counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab], same=[(c, *t) for c, t in zip(T.CODES, same)])


def run_score(dl, out, name):
    rows, s = reading_groups(dl, name)
    info = attrs(dl, name)
    gate = {x["group"]: x for x in json.loads((out / f"gate_{name}.json").read_text())}
    res = dict(reading=name, all=stat(rows), groups={}, families={})
    if name == "ZL3b":
        ref = json.loads((Path(__file__).resolve().parents[1] / "results/t721/score_ZL3b.json").read_text())["post"]
        if (res["all"]["total"], res["all"]["n"]) != (ref["total"], ref["n"]) or abs(res["all"]["expected"] - ref["expected"]) > 1e-9:
            raise ValueError("all pairs differ from T721's")
    for fam in FAMILIES:
        for g, v in sorted(s[fam].items()):
            key = f"{fam}|{g}"
            res["groups"][key] = dict(stat(v, gate[key]["testable"]), testable=gate[key]["testable"])
        left = sum(1 for r in rows if info[r[0]][ATTR[fam]] is None)
        if sum(len(v) for v in s[fam].values()) != len(rows) - left:
            raise ValueError(f"{fam} groups do not add back")
        res["families"][fam] = verdict_of({k.split("|", 1)[1]: (v["testable"], v["p"]) for k, v in res["groups"].items() if k.startswith(fam + "|")})
    res["overall"] = overall(res["families"])
    (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
    print(name, res["families"], res["overall"], flush=True)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(out):
    md = ["# T736: is the restart tie after a plant stem shared by every hand and section?\n"]
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in READINGS if (out / f"score_{n}.json").exists()}
    for n, s in sc.items():
        md.append(f"**{n}**: hands {s['families']['hand']}, sections {s['families']['section']}, Currier {s['families']['currier']}. Overall (hands and sections): "
                  f"**{s['overall']}**.\n")
    inv = out / "inventory.md"
    if inv.exists():
        md += ["## Groups (pairs and pages)\n", inv.read_text()]
    for n, s in sc.items():
        gate = json.loads((out / f"gate_{n}.json").read_text())
        md.append(f"## {n}: power gate (exchanged data only)\n")
        md += table(["Group", "Pairs", "Pages", "Exact E", "Cut (p < .05)", "Planted total", "Completed", "Detected of 20", "False of 20", "Gate"],
                    [(x["group"], x["pairs"], x["pages"], f"{x['expected']:.2f}" if "expected" in x else "-", x.get("cut", "-"), x.get("target", "-"),
                      x.get("completed", "-"), x.get("detected", "-"), x.get("false", "-"),
                      "testable" if x["testable"] else ("below floor" if x.get("floor") else "untestable")) for x in gate]) + [""]
        md.append(f"## {n}: observed (p and interval for gated groups; counts for all are descriptive)\n")
        a = s["all"]
        rows = [("all pairs", a["n"], a["pages"], a["total"], f"{a['expected']:.1f}", f"{a['oe']:.2f}", f"{a['lo']:.2f} to {a['hi']:.2f}", f"{a['p']:.4f}", "-")]
        for k, v in s["groups"].items():
            rows.append((k, v["n"], v["pages"], v["total"], f"{v['expected']:.1f}", f"{v['oe']:.2f}" if v["oe"] is not None else "-",
                         f"{v['lo']:.2f} to {v['hi']:.2f}" if v["testable"] else "-", f"{v['p']:.4f}" if v["testable"] else "-", "yes" if v["testable"] else "no"))
        md += table(["Group", "Pairs", "Pages", "Total O", "Total E", "O/E", "Interval", "p", "Testable"], rows) + [""]
        names7 = [f"{x}>{y}" for x, y in T.SEVEN_NAMES]
        md.append(f"### {n}: O/E per pair (descriptive)\n")
        md += table(["Group", *names7], [(k, *((f"{o}/{e:.1f}" if e else f"{o}/0") for o, e in zip(v["counts"], v["exp_by_pair"]))) for k, v in s["groups"].items()]) + [""]
        md.append(f"### {n}: same-glyph O/E (descriptive; O/E where E is at least 1)\n")
        keys = list(s["groups"])
        md += table(["Class", *keys], [(c, *((f"{v['same'][i][1]}/{v['same'][i][2]:.1f} = {v['same'][i][1] / v['same'][i][2]:.2f}" if v["same"][i][2] >= 1 else "-")
                                             for v in s["groups"].values())) for i, c in enumerate(T.CODES) if c in "CodyH"]) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t736.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase, rest = ARGS[6], [a for a in ARGS[7:] if not a.startswith("--")]
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "inventory":
        fixture()
        run_inventory(dl, out)
    elif phase == "gate":
        fixture()
        run_gate(dl, out, rest[0])
    elif phase == "score":
        run_score(dl, out, rest[0])
    else:
        run_report(out)

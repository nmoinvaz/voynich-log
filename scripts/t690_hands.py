"""T690. Are items 2 and 7 (the junction, word as one unit) shared by every hand? Plan: results/t690/plan.md.

Usage: t690_hands.py REPO BIBLES SCRIPTS DL OUTDIR MODE [READING] [CELL,...]
MODES: repro | gate | score | report.  READING is ZL3b or IT2a.  CELL is 1, 2, 3, 5 or A-1.
Items run through t389_panel's own core functions (T325 screen with T327's pairings; T367 profile), unchanged.
"""
import collections
import json
import random
import sys
import time
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t389_panel as P  # noqa: E402
import t414_load as TL  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t362_square as Q  # noqa: E402
import t367_word_profile as WP  # noqa: E402
sys.argv = ARGS

READINGS = ("ZL3b", "IT2a")
FILE = {"ZL3b": "ZL", "IT2a": "IT2a"}
CELLS = {"1": ("1", "A"), "2": ("2", "B"), "3": ("3", "B"), "5": ("5", "B"), "A-1": (None, "A")}
SEEDS = {"A": 7, "B": 1007}
FRESH, GATE_HITS, MIX, NDRAW = 20, 16, .5, 20
LOGGED_ZL = {"A": dict(mi_z=33.30050330558991, same_oe=0.7338028688373465, same_z=-6.787043965990061, n=9637),
             "B": dict(mi_z=102.23941684106141, same_oe=0.8002276509696724, same_z=-6.759684803565187, n=20530)}
LOGGED_ZL7 = {"A": dict(R_es=0.18459368903963239, R_ee=0.08777768826530563, R_ss=0.1136166123282194),
              "B": dict(R_es=0.18014337935463481, R_ee=0.06437156217377993, R_ss=0.08995524639871508)}
LOGGED_IT7 = {"A": (.17, .09, .11), "B": (.18, .06, .11)}


def load(repo, reading):
    """rows (zl_lines format) and headers of the reading's file."""
    if reading == "ZL3b":
        return P.zl_lines(repo), P.headers(repo)
    return TL.lines_any(repo, "IT2a"), TL.headers_any(repo, "IT2a")


def hand_of(hdr, page):
    return hdr.get(page, {}).get("H")


def cell_rows(rows, hdr, cell):
    h, lang = CELLS[cell]
    out = []
    for r in rows:
        if r[0] != lang:
            continue
        ph = hand_of(hdr, r[1])
        if ph is None:
            continue
        if (h is not None and ph == h) or (h is None and ph != "1"):
            out.append(r)
    return out


def paras_of(rows, hdr, lang):
    return T.build(rows, lang, hdr)


def units_of(paras):
    return [dict(page=u["page"], sec=u["sec"], lines=[[tuple(w) for w in l if w] for l in u["lines"]]) for u in paras]


def words_of(paras):
    return sum(len(l) for p in paras for l in p["lines"])


def lines_of(paras):
    return sum(len(p["lines"]) for p in paras)


# ---- item 2: the per-language block of t389_panel.item2, unchanged ----

def item2_cell(paras, lang, seed=None):
    T.PAIRINGS = {"word i -> word i+1": T.H_FEATS}
    s = SEEDS[lang] if seed is None else seed
    R = {(d["pairing"], d["fx"], d["fy"]): d for d in T.screen(paras, s + 13)}
    j = R[("word i -> word i+1", "L", "F")]
    return dict(n=j["n"], mi_z=j["mi_z"], same_oe=j["same_O"] / j["same_E"], same_z=j["same_z"],
                pos=j["mi_z"] >= T.ZCUT and j["same_z"] <= -T.ZCUT)


# ---- item 7: the per-language block of t389_panel.item7, unchanged ----

def item7_cell(units, lang):
    p = WP.profile(units, random.Random(367))
    call = {}
    for k, (lo, hi) in P.R367[lang].items():
        v = p[k]
        call[k] = "out" if v < lo / 2 or v > hi * 2 else "in" if lo / 1.5 <= v <= hi * 1.5 else "edge"
    return dict(cov=p["cov"], within=p["within"], **{k: p[k] for k in P.R367[lang]}, call=call,
                verdict="not word-like" if "out" in call.values() else "word-like" if all(c == "in" for c in call.values()) else "undecided")


# ---- plants for item 2 ----

def junction_table(paras):
    """Pooled counts of first glyph given the previous word's last glyph, in-line pairs."""
    c = collections.defaultdict(collections.Counter)
    for p in paras:
        for l in p["lines"]:
            for a, b in zip(l, l[1:]):
                c[a[-1]][b[0]] += 1
    return {k: (list(v), list(v.values())) for k, v in c.items()}


def first_marginal(paras):
    c = collections.Counter(w[0] for p in paras for l in p["lines"] for w in l)
    return list(c), list(c.values())


def plant_table(paras, tab, rng, mix=MIX):
    """Plant 1: each word after the first in a line has its first glyph redrawn with probability mix from the
    pooled ZL first glyph given the previous word's last glyph."""
    out = []
    for p in paras:
        lines = []
        for l in p["lines"]:
            l = list(l)
            for k in range(1, len(l)):
                t = tab.get(l[k - 1][-1])
                if t and rng.random() < mix:
                    l[k] = (rng.choices(t[0], t[1])[0],) + tuple(l[k][1:])
            lines.append(l)
        out.append(dict(p, lines=lines))
    return out


def plant_avoid(paras, marg, q, rng):
    """Plant 2, T327's right-margin avoidance moved to the junction slot: when a word's first glyph equals the
    previous word's last glyph, it is replaced with probability q by another first glyph."""
    gs, ws = marg
    out = []
    for p in paras:
        lines = []
        for l in p["lines"]:
            l = list(l)
            for k in range(1, len(l)):
                if l[k][0] == l[k - 1][-1] and rng.random() < q:
                    g = rng.choices([x for x in gs], [w if x != l[k][0] else 0 for x, w in zip(gs, ws)])[0]
                    l[k] = (g,) + tuple(l[k][1:])
            lines.append(l)
        out.append(dict(p, lines=lines))
    return out


def pooled(rows, hdr):
    return {l: paras_of(rows, hdr, l) for l in "AB"}


def repro(repo, out):
    res = {}
    for reading in READINGS:
        rows, hdr = load(repo, reading)
        pp = pooled(rows, hdr)
        r2 = {l: item2_cell(pp[l], l) for l in "AB"}
        r7 = {l: item7_cell(units_of(pp[l]), l) for l in "AB"}
        # the same blocks through t389_panel's own item functions
        X = dict(P=pp, U={l: units_of(pp[l]) for l in "AB"})
        i2, i7 = P.item2(X)["res"], P.item7(X)["res"]
        same = all(r2[l][k] == i2[l][k] for l in "AB" for k in ("mi_z", "same_oe", "same_z", "n")) and \
            all(r7[l][k] == i7[l][k] for l in "AB" for k in ("R_es", "R_ee", "R_ss"))
        res[reading] = dict(item2=r2, item7=r7, same_as_item_functions=same,
                            units_equal_layout_units=(reading != "ZL3b") or all(units_of(pp[l]) == Q.layout_units(repo, l) for l in "AB"))
    z = res["ZL3b"]
    ok2 = all(abs(z["item2"][l][k] - LOGGED_ZL[l][k]) < 1e-9 for l in "AB" for k in LOGGED_ZL[l])
    ok7 = all(abs(z["item7"][l][k] - LOGGED_ZL7[l][k]) < 1e-9 for l in "AB" for k in LOGGED_ZL7[l])
    i = res["IT2a"]["item7"]
    ok7i = all(tuple(round(i[l][k], 2) for k in ("R_es", "R_ee", "R_ss")) == LOGGED_IT7[l] for l in "AB")
    res["checks"] = dict(zl_item2_equals_t389=ok2, zl_item7_equals_t389=ok7, it2a_item7_equals_t414=ok7i,
                         both_paths_equal=all(res[r]["same_as_item_functions"] and res[r]["units_equal_layout_units"] for r in READINGS))
    (out / "repro.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res["checks"]), flush=True)
    for r in READINGS:
        print(r, {l: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res[r]["item2"][l].items()} for l in "AB"}, flush=True)
        print(r, {l: {k: (round(res[r]["item7"][l][k], 3)) for k in ("R_es", "R_ee", "R_ss")} for l in "AB"}, flush=True)
    if not all(res["checks"].values()):
        sys.exit("reproduction failed")


def gate_cell(repo, reading, cell, out):
    rows, hdr = load(repo, reading)
    h, lang = CELLS[cell]
    ref = paras_of(rows, hdr, lang)
    tab, marg = junction_table(ref), first_marginal(ref)
    base_oe = item2_cell(ref, lang)["same_oe"]
    q = .5 * (1 - base_oe)
    paras = paras_of(cell_rows(rows, hdr, cell), hdr, lang)
    rec = dict(reading=reading, cell=cell, lang=lang, paragraphs=len(paras), lines=lines_of(paras), words=words_of(paras),
               pooled_same_oe=base_oe, q_avoid=q, mix=MIX, fresh=[])
    for i in range(FRESH):
        seed = f"690-{reading}-{cell}-{i}"
        base = T.negative(paras, random.Random(seed).randrange(10 ** 9))
        r0 = item2_cell(base, lang)
        r1 = item2_cell(plant_table(base, tab, random.Random(seed + "t")), lang)
        r2 = item2_cell(plant_avoid(base, marg, q, random.Random(seed + "a")), lang)
        rec["fresh"].append(dict(unplanted=r0, table=r1, avoid=r2))
        print(reading, cell, i, round(r0["mi_z"], 1), round(r1["mi_z"], 1), round(r1["same_z"], 1), round(r2["mi_z"], 1), round(r2["same_z"], 1), flush=True)
    for k in ("unplanted", "table", "avoid"):
        rec[f"hits_{k}"] = sum(f[k]["pos"] for f in rec["fresh"])
        rec[f"hits_{k}_mi"] = sum(f[k]["mi_z"] >= T.ZCUT for f in rec["fresh"])
        rec[f"hits_{k}_same"] = sum(f[k]["same_z"] <= -T.ZCUT for f in rec["fresh"])
    rec["testable"] = rec["hits_table"] >= GATE_HITS
    rec["testable_avoid"] = rec["hits_avoid"] >= GATE_HITS
    rec["testable_mi"] = rec["hits_table_mi"] >= GATE_HITS
    rec["testable_same"] = rec["hits_table_same"] >= GATE_HITS
    (out / f"gate_{reading}_{cell}.json").write_text(json.dumps(rec, indent=1))
    print("GATE", reading, cell, {k: rec[f"hits_{k}"] for k in ("unplanted", "table", "avoid")}, flush=True)


def spread(rows_all, hdr, lang, target_words, rng):
    """Random whole pages of the language until the word count reaches the hand's: one draw."""
    pages = collections.defaultdict(list)
    for r in rows_all:
        if r[0] == lang:
            pages[r[1]].append(r)
    names = sorted(pages)
    rng.shuffle(names)
    chosen, n = [], 0
    for pg in names:
        if n >= target_words:
            break
        chosen += pages[pg]
        n += sum(len(r[2]) for r in pages[pg])
    chosen.sort(key=lambda r: rows_all.index(r))
    return chosen


def score_cell(repo, reading, cell, out):
    gate = json.loads((out / f"gate_{reading}_{cell}.json").read_text())
    rows, hdr = load(repo, reading)
    h, lang = CELLS[cell]
    paras = paras_of(cell_rows(rows, hdr, cell), hdr, lang)
    rec = dict(reading=reading, cell=cell, lang=lang, paragraphs=len(paras), lines=lines_of(paras), words=words_of(paras),
               **{k: gate[k] for k in gate if k.startswith(("hits_", "testable"))})
    rec["item2"] = item2_cell(paras, lang)
    rec["item7"] = item7_cell(units_of(paras), lang)
    draws = []
    rng = random.Random(f"690-spread-{reading}-{cell}")
    for _ in range(NDRAW):
        sub = spread(rows, hdr, lang, rec["words"], rng)
        d = item7_cell(units_of(paras_of(sub, hdr, lang)), lang)
        draws.append({k: d[k] for k in ("R_es", "R_ee", "R_ss", "verdict")})
    rec["item7_draws"] = draws
    (out / f"score_{reading}_{cell}.json").write_text(json.dumps(rec, indent=1))
    print("SCORE", reading, cell, rec["item2"]["pos"], rec["item7"]["verdict"], flush=True)


def call(rows):
    ok = {g: r for g, r in rows.items() if r["testable"]}
    if len(ok) < 2:
        return "untestable"
    pos = [g for g, r in ok.items() if r["pos"]]
    if len(pos) == len(ok):
        return "shared"
    if len(pos) == 1:
        return "one hand's"
    return "mixed"


def report(out):
    md = ["# T690 · Are items 2 and 7 shared by every hand?\n"]
    verdicts = {}
    for reading in READINGS:
        sc = {c: json.loads((out / f"score_{reading}_{c}.json").read_text()) for c in CELLS if (out / f"score_{reading}_{c}.json").exists()}
        if not sc:
            continue
        hands = {c: dict(testable=v["testable"], pos=v["item2"]["pos"]) for c, v in sc.items() if c != "A-1"}
        verdicts[reading] = call(hands)
        md.append(f"## {reading}\n\n### Item 2: junction (L -> F, in-line)\n\nVerdict: **{verdicts[reading]}**. Positive = MI z >= 4 and same-glyph z <= -4 (the item's own call).\n")
        md.append("| Cell | Lines | Pairs | Plant hits /20 | Avoid-plant hits /20 | False /20 | Gate | MI z | Same O/E | Same z | Positive |")
        md.append("|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|")
        for c, v in sc.items():
            i = v["item2"]
            md.append(f"| {c} | {v['lines']} | {i['n']} | {v['hits_table']} | {v['hits_avoid']} | {v['hits_unplanted']} | {'testable' if v['testable'] else 'untestable'} | "
                      f"{i['mi_z']:.1f} | {i['same_oe']:.2f} | {i['same_z']:.1f} | {'yes' if i['pos'] else 'no'} |")
        md.append("\nExploratory halves of item 2, each with its own gate (plant found in >= 16 of 20 on that half alone):\n")
        md.append("| Cell | MI half: plant hits | MI z >= 4 | Same-glyph half: plant hits | Same z <= -4 |")
        md.append("|---|---:|---|---:|---|")
        for c, v in sc.items():
            i = v["item2"]
            md.append(f"| {c} | {v['hits_table_mi']} ({'testable' if v['testable_mi'] else 'untestable'}) | {'yes' if i['mi_z'] >= 4 else 'no'} | "
                      f"{v['hits_table_same']} ({'testable' if v['testable_same'] else 'untestable'}) | {'yes' if i['same_z'] <= -4 else 'no'} |")
        for name, key, f in (("MI half", "testable_mi", lambda i: i["mi_z"] >= 4), ("same-glyph half", "testable_same", lambda i: i["same_z"] <= -4)):
            hv = {c: dict(testable=v[key], pos=f(v["item2"])) for c, v in sc.items() if c != "A-1"}
            md.append(f"\n- {name}: **{call(hv)}**")
        md.append(f"\n### Item 7: word as one unit (descriptive only: no plant in its history)\n")
        md.append("| Cell | Words | Table covers | R end-start | R end-end | R start-start | Item's call | Calls | Draw spread R es / ee / ss (min-max of 20 equal-size draws) | Draws word-like |")
        md.append("|---|---:|---:|---:|---:|---:|---|---|---|---:|")
        for c, v in sc.items():
            i = v["item7"]; d = v["item7_draws"]
            rg = " / ".join(f"{min(x[k] for x in d):.2f}-{max(x[k] for x in d):.2f}" for k in ("R_es", "R_ee", "R_ss"))
            md.append(f"| {c} | {v['words']} | {i['cov']:.0%} | {i['R_es']:.2f} | {i['R_ee']:.2f} | {i['R_ss']:.2f} | {i['verdict']} | "
                      f"{'/'.join(i['call'][k] for k in ('R_es', 'R_ee', 'R_ss'))} | {rg} | {sum(x['verdict'] == 'word-like' for x in d)}/{len(d)} |")
        md.append("")
    (out / "t690.md").write_text("\n".join(md) + "\n")
    (out / "verdicts.json").write_text(json.dumps(verdicts))
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    P.setup(repo, ARGS[2], dl)
    mode = ARGS[6]
    if mode == "repro":
        repro(repo, out)
    elif mode == "report":
        report(out)
    else:
        reading = ARGS[7]
        for c in ARGS[8].split(","):
            (gate_cell if mode == "gate" else score_cell)(repo, reading, c, out)

"""T691. Are items 4 and 5 of STRUCTURE.md (junction stops at breaks, no key at line openings) shared by every hand? Plan: results/t691/plan.md.

Usage: t691_hands.py REPO BIBLES SCRIPTS DL OUTDIR PHASE [READING] [ITEM] [GROUPS] [NPLANTS]
PHASE: repro | gate | score.  READING: ZL3b or IT2a.  ITEM: 4 or 5.  GROUPS: comma list of 1,2,3,4,5,A-1 (default all).
Item functions come from t389_panel unchanged. Hands come from t668_hands' header loader ($H of the reading's own file).
"""
import collections, json, math, random, sys, time
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t389_panel as P  # noqa: E402
import t668_hands as H  # noqa: E402
import t414_load as TL  # noqa: E402
import t328_gap_junction as J  # noqa: E402
import t326_opening_key as K  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t380_reset_without_forms as RF  # noqa: E402
sys.argv = ARGS

READINGS = {"ZL3b": "ZL", "IT2a": "IT2a"}
GROUPS = ["1", "2", "3", "4", "5", "A-1"]
NPLANTS, GATE_HITS, MIN_LINES = 20, 16, 50
RATE = .5
KEY_SWAPS = K.KEY
LOGGED = {"4": dict(brk_z=-1.3, gap_z=1.31), "5": dict(combined=1.02)}


class Reading:
    def __init__(self, repo, dl, name):
        self.name, self.path = name, Path(dl) / "ivtff" / f"{name}-n.txt"
        hdr = H.pos.study.roles.headers(self.path)
        self.hand = {pg: h.get("H") for pg, h in hdr.items()}
        self.lang = {pg: h.get("L") for pg, h in hdr.items()}
        self.L = J.lines(self.path)
        self.rows = TL.lines_any(repo, READINGS[name])
        self.hdr = TL.headers_any(repo, READINGS[name])

    def has(self, g, page):
        h = self.hand.get(page)
        if h is None:
            return False
        if g == "A-1":
            return self.lang.get(page) == "A" and h != "1"
        return h == g

    def L_of(self, g): return [l for l in self.L if self.has(g, l[1])]

    def paras_of(self, g):
        rows = [r for r in self.rows if self.has(g, r[1])]
        return T.build(rows, "A", self.hdr) + T.build(rows, "B", self.hdr)


# ---------- item 4: the break half of the panel's item4, called the way its own rule calls it ----------

def brk_call(L):
    J.NPERM = 200
    m = RF.compare(J.pairs(L), "break", set(), set(), random.Random(380), RF.NREF)
    return dict(m, call=("no power" if m["s50"] < 4 else "runs on" if m["z"] >= 3 and m["z"] >= m["s5"] else "stops" if m["z"] < 2 else "undecided"))


def break_pairs(L):
    """(line index i, i+1) for each line break inside a paragraph, as J.pairs sees it."""
    return [(i, i + 1) for i in range(len(L) - 1) if not L[i][5] and L[i + 1][1] == L[i][1] and not L[i + 1][4]]


def copy_L(L): return [(lg, pg, [list(w) for w in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in L]


def fresh_L(L, rng):
    """The item's null on the break pairs: right glyphs permuted within (page, next line is one word)."""
    X = copy_L(L); st = collections.defaultdict(list)
    for i, j in break_pairs(X): st[(X[j][1], len(X[j][2]) == 1)].append(j)
    for idx in st.values():
        v = [X[j][2][0][0] for j in idx]; rng.shuffle(v)
        for j, g in zip(idx, v): X[j][2][0][0] = g
    return X


def space_table(L):
    t = collections.defaultdict(collections.Counter)
    for kind, _, _, a, b in J.pairs(L):
        if kind == "space": t[a][b] += 1
    return t


def plant_L(X, table, rng, rate=RATE):
    """Carry the hand's own in-line junction across a fraction of its line breaks."""
    for i, j in break_pairs(X):
        left = X[i][2][-1][-1]
        if left in table and rng.random() < rate:
            c = table[left]; X[j][2][0][0] = rng.choices(list(c), list(c.values()))[0]
    return X


# ---------- item 5 ----------

def eligible(p, li): return li > 0 and len(p["lines"][li]) >= 6


def fresh_P(paras, rng):
    """The item's null on the openings: first glyphs permuted within (page, last-line flag) among lines of 6+ words."""
    out = [dict(p, lines=[l[:] for l in p["lines"]]) for p in paras]; st = collections.defaultdict(list)
    for pi, p in enumerate(out):
        for li in range(len(p["lines"])):
            if eligible(p, li): st[(p["page"], li == len(p["lines"]) - 1)].append((pi, li))
    for idx in st.values():
        v = [out[pi]["lines"][li][0][0] for pi, li in idx]; rng.shuffle(v)
        for (pi, li), g in zip(idx, v):
            l = out[pi]["lines"][li]; l[0] = (g,) + l[0][1:]
    return out


def plant_P(paras, rng, rate=RATE):
    full = K.plant_key(paras, KEY_SWAPS)
    return [dict(p, lines=[(fl if li > 0 and rng.random() < rate else l) for li, (l, fl) in enumerate(zip(p["lines"], q["lines"]))]) for p, q in zip(paras, full)]


# ---------- gate and score ----------

def run_item(item, R, g, L=None, paras=None):
    if item == "4":
        return P.item4({"L": L if L is not None else R.L_of(g)})
    return P.item5({"P": {"X": paras if paras is not None else R.paras_of(g)}})


def gate(R, item, g, out, nplants, lo=0, hi=None):
    n_lines = len(R.L_of(g))
    rec = dict(reading=R.name, item=item, group=g, lines=n_lines, plants=nplants, rate=RATE)
    if n_lines < MIN_LINES:
        rec.update(testable=False, skipped=f"{n_lines} lines of paragraph text (floor {MIN_LINES})"); return rec
    hi = nplants if hi is None else hi; rows = []
    if item == "4":
        L0 = R.L_of(g); table = space_table(L0)
        for k in range(lo, hi):
            rng = random.Random(f"691-{R.name}-{item}-{g}-{k}")
            f = fresh_L(L0, rng); fp = fresh_L(L0, rng)
            plant_L(fp, table, rng)
            a, b = brk_call(f), brk_call(fp)
            rows.append(dict(null_z=a["z"], null_s50=a["s50"], null_call=a["call"], plant_z=b["z"], plant_s5=b["s5"], plant_s50=b["s50"], plant_call=b["call"],
                             found=b["call"] not in ("stops", "no power"), false=a["call"] not in ("stops", "no power")))
            print(f"  {R.name} item4 {g} plant {k}: null {a['call']} z {a['z']:.1f} | plant {b['call']} z {b['z']:.1f} (s5 {b['s5']:.1f}, s50 {b['s50']:.1f})", flush=True)
    else:
        P0 = R.paras_of(g)
        for k in range(lo, hi):
            rng = random.Random(f"691-{R.name}-{item}-{g}-{k}")
            f = fresh_P(P0, rng); fp = plant_P(fresh_P(P0, rng), rng)
            a, b = run_item("5", R, g, paras=f), run_item("5", R, g, paras=fp)
            if a["positive"] is None or b["positive"] is None:
                rec.update(testable=False, skipped=a.get("note") or b.get("note")); return rec
            rows.append(dict(null_z=a["res"]["combined"], plant_z=b["res"]["combined"], found=b["positive"] is False, false=a["positive"] is False))
            print(f"  {R.name} item5 {g} plant {k}: null z {a['res']['combined']:.2f} | plant z {b['res']['combined']:.2f}", flush=True)
    found, false = sum(r["found"] for r in rows), sum(r["false"] for r in rows)
    rec.update(rows=rows, found=found, false=false, lo=lo, hi=hi, testable=found >= GATE_HITS)
    return rec


def score(R, item, g):
    L0 = R.L_of(g); n = len(L0); rec = dict(reading=R.name, item=item, group=g, lines=n)
    if g == "4" or n == 0:
        rec.update(positive=None, note="no paragraph lines"); return rec
    t0 = time.time(); r = run_item(item, R, g)
    rec.update(positive=r["positive"], score=r["score"], res=r["res"], note=r.get("note"), secs=round(time.time() - t0, 1))
    return rec


def repro(R, item):
    V = P.voynich()
    if item == "4":
        L = R.L
        r = P.item4({"L": L}); b = brk_call(L)
        res = dict(brk_z=r["res"]["brk"]["z"], brk_call=r["res"]["brk"]["call"], gap_z=r["res"]["gap"]["z"], gap_verdict=r["res"]["gap"]["verdict"], positive=r["positive"],
                   brk_call_replica=b["call"], brk_z_replica=b["z"], n_break=r["res"]["brk"]["n"], n_gap=r["res"]["gap"]["n"])
        if R.name == "ZL3b":
            assert L == V["L"] or [tuple(map(tuple, l[2])) for l in L] == [tuple(map(tuple, l[2])) for l in V["L"]], "loader differs from the panel's"
            res["matches_logged"] = round(res["brk_z"], 1) == LOGGED["4"]["brk_z"] and round(res["gap_z"], 2) == LOGGED["4"]["gap_z"] and abs(b["z"] - res["brk_z"]) < 1e-9
    else:
        paras = {l: T.build(R.rows, l, R.hdr) for l in "AB"}
        if R.name == "ZL3b":
            assert paras == V["P"], "layout differs from the panel's"
        r = P.item5({"P": paras})
        x = P.item5({"P": {"X": paras["A"] + paras["B"]}})
        res = dict(combined=r["res"]["combined"], A=r["res"]["A"], B=r["res"]["B"], positive=r["positive"], pooled_one_layout_z=x["res"]["combined"], pooled_one_layout_lines=x["res"]["X"]["lines"])
        if R.name == "ZL3b": res["matches_logged"] = round(res["combined"], 2) == LOGGED["5"]["combined"]
    return dict(reading=R.name, item=item, group="pooled", **res)


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    phase, reading, item = ARGS[6], ARGS[7], ARGS[8]
    groups = ARGS[9].split(",") if len(ARGS) > 9 and ARGS[9] != "all" else GROUPS
    lo, hi = (map(int, ARGS[10].split(":")) if len(ARGS) > 10 else (0, NPLANTS)); nplants = NPLANTS
    P.setup(repo, ARGS[2], dl); out.mkdir(parents=True, exist_ok=True)
    R = Reading(repo, dl, reading)
    if phase == "repro":
        rec = repro(R, item)
        (out / f"repro_{reading}_{item}.json").write_text(json.dumps(rec, indent=1, default=str)); print(json.dumps(rec, default=str))
    else:
        for g in groups:
            t0 = time.time()
            rec = gate(R, item, g, out, nplants, lo, hi) if phase == "gate" else score(R, item, g)
            rec["wall"] = round(time.time() - t0, 1)
            (out / (f"{phase}_{reading}_{item}_{g}_{lo}-{hi}.json" if phase == "gate" else f"{phase}_{reading}_{item}_{g}.json")).write_text(json.dumps(rec, indent=1, default=str))
            print(phase, reading, item, g, {k: v for k, v in rec.items() if k not in ("rows", "res")}, flush=True)

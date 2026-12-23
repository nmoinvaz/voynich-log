#!/usr/bin/env python3
"""T1654: does the room left before the line's end, or the distance written, set the twin choice?

Method: results/t1654/plan.md. Standard library only; reuses t1610.py (reader, tokens, z).

  t1654_run.py selftest
  t1654_run.py check DL              IT2a read here equals T1610's tokens and z
  t1654_run.py time DL               time shuffled IT2a copies
  t1654_run.py counts DL             GC2a line and token counts (no position)
  t1654_run.py forecast DL OUT       calibration and power forecast on shuffled GC2a copies
  t1654_run.py control DL OUT        positive control (and unplanted copies) on shuffled GC2a copies
  t1654_run.py score DL OUT          GC2a deciding, IT2a exploratory, reported splits, verdict
"""
import math
import os
import random
import re
import sys
import time
from operator import mul

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1610 as T  # noqa: E402
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

PAIRS = T.PAIRS
NBOOT = 1000
SEED = 1654
HI, LO = 950, 50
NFORE = 100
NCTL = 20
PASS_CTL = 18
POWER_BAR = 0.97
MIN_CLASS = 200
UNDEF_MAX = 0.05
ARMS = ("room", "ink")
ARMVAR = {"room": 3, "ink": 1}
IT2A = "IT2a-n.txt"
GC2A = "GC2a-n.txt"


class Line:
    __slots__ = ("page", "lang", "num", "ws", "tok", "gap")

    def __init__(self, page, lang, num, ws, gap):
        self.page, self.lang, self.num, self.ws, self.gap = page, lang, num, ws, gap
        self.tok = T.tokens_of(ws, False)


def render_words(text, table, keep_bang=False):
    """Words of a locus text in EVA through the table; a word holding ? (or ! unless kept) is dropped."""
    out = []
    for units in iv.tokens(text)[0]:
        native = re.sub(r"@\d{3};", "@", "".join(units))
        w = iv.eva_word(units, table).replace("'", "")
        if "?" in w or "?" in native or ("!" in native and not keep_bang):
            continue
        out.append((w, 0, False))
    return out


def read_file(path, encoding, words_fn, locators, minw, gaps_fn):
    lines, lang, page = [], "?", ""
    with open(path, encoding=encoding, newline="") as f:
        for raw in f:
            ln = raw.rstrip("\r\n")
            if ln.startswith("#"):
                continue
            m = T.PAGE.match(ln)
            if m:
                page = m.group(1)
                mm = re.search(r"\$L=(\S)", m.group(2))
                lang = mm.group(1) if mm else "?"
                continue
            m = T.LOCUS.match(ln)
            if not m or m.group(3)[0] not in locators:
                continue
            ws = words_fn(m.group(4))
            if len(ws) < minw:
                continue
            num = int(m.group(2))
            lines.append(Line(page, lang, num, ws, gaps_fn(page, num, m.group(4))))
    return lines


def read_it2a(dl, locators="@+=*", minw=3):
    return read_file(os.path.join(dl, IT2A), "latin-1", lambda t: T.words_of(t, False), locators, minw,
                     lambda page, num, text: "<->" in text)


def gap_set(dl):
    """(page, locus) of paragraph loci that carry a gap in ZL3b or IT2a (T442's gap_loci)."""
    out = set()
    for fn in ("ZL3b-n.txt", IT2A):
        for l in iv.read(os.path.join(dl, fn))[1]:
            if l["ltype"].startswith("P") and "-" in l["seps"]:
                out.add((l["page"], l["num"]))
    return out


def read_gc(dl, locators="@+=*", minw=3, keep_bang=False):
    table = t442_load.tables()["GC"]
    gaps = gap_set(dl)
    return read_file(os.path.join(dl, GC2A), "utf-8", lambda t: render_words(t, table, keep_bang), locators, minw,
                     lambda page, num, text: (page, num) in gaps)


class Pop:
    """A fixed population of lines with the line bootstrap rows shared by every evaluation."""

    def __init__(self, lines, seed=SEED):
        self.lines = lines
        self.L = len(lines)
        boots = T.make_boots(self.L, NBOOT, seed)
        self.idx = {p: [i for i, l in enumerate(lines) if l.tok[p]] for p in PAIRS}
        self.rows = {p: T.restrict(boots, self.idx[p]) for p in PAIRS}


def columns(pop, toks, p):
    lp, c, ink, room = [], [], [], []
    for k, li in enumerate(pop.idx[p]):
        for t in toks[li][p]:
            lp.append(k)
            c.append(t[0])
            ink.append(t[1])
            room.append(t[3])
    return lp, c, ink, room


def z_pair(nA, n, SAi, Si, SSi, SAr, Sr, SSr):
    """(z_ink, z_room) from class-A sums and all-token sums; B is all minus A."""
    nB = n - nA
    if nA < 2 or nB < 2:
        return None, None
    return (T.zval(nA, nB, SAi, SSi, Si - SAi, 0.0), T.zval(nA, nB, SAr, SSr, Sr - SAr, 0.0))


def sums_of(m, lp, c, ink, room):
    """Per line: class-A count, A sum of ink, A sum of room (room is minus the room left)."""
    v = [[0.0] * m for _ in range(3)]
    for q, a, x, r in zip(lp, c, ink, room):
        if a:
            v[0][q] += 1
            v[1][q] += x
            v[2][q] += r
    return v


def all_sums(m, lp, ink, room):
    v = [[0.0] * m for _ in range(5)]
    for q, x, r in zip(lp, ink, room):
        v[0][q] += 1
        v[1][q] += x
        v[2][q] += x * x
        v[3][q] += r
        v[4][q] += r * r
    return v


def evaluate(pop, toks, specs):
    """Per spec name (None = real labels; (arm, cal, seed) = planted labels): z_room - z_ink per pair and pooled."""
    obs = {k: {} for k in specs}
    zz = {k: {} for k in specs}
    for p in PAIRS:
        lp, c0, ink, room = columns(pop, toks, p)
        m = len(pop.idx[p])
        shared = all_sums(m, lp, ink, room)
        tot = [sum(x) for x in shared]
        cs = {}
        for k, plant in specs.items():
            if plant is None:
                cs[k] = c0
                continue
            arm, cal, seed = plant
            b, a, mean, sd = cal[p]
            xs = ink if arm == "ink" else room
            rnd = random.Random("%s:plant:%s" % (seed, p))
            cs[k] = [1 if rnd.random() < T.sigmoid(a + b * (x - mean) / sd) else 0 for x in xs]
        vs = {k: sums_of(m, lp, cs[k], ink, room) for k in specs}
        for k in specs:
            d = [sum(x) for x in vs[k]]
            zi, zr = z_pair(d[0], tot[0], d[1], tot[1], tot[2], d[2], tot[3], tot[4])
            obs[k][p] = (zi, zr, int(d[0]), int(tot[0] - d[0]))
            zz[k][p] = []
        for row in pop.rows[p]:
            e = [sum(map(mul, row, x)) for x in shared]
            for k in specs:
                f = [sum(map(mul, row, x)) for x in vs[k]]
                bi, br = z_pair(f[0], e[0], f[1], e[1], e[2], f[2], e[3], e[4])
                zz[k][p].append(None if bi is None or br is None else (br - bi, e[0]))
    res = {}
    for k in specs:
        pooled = []
        for b in range(NBOOT):
            parts = [zz[k][p][b] for p in PAIRS]
            pooled.append(None if None in parts else sum(x * w for x, w in parts) / sum(w for _, w in parts))
        n = sum(obs[k][p][2] + obs[k][p][3] for p in PAIRS)
        s_obs = None
        if all(obs[k][p][0] is not None and obs[k][p][1] is not None for p in PAIRS):
            s_obs = sum((obs[k][p][1] - obs[k][p][0]) * (obs[k][p][2] + obs[k][p][3]) for p in PAIRS) / n
        res[k] = dict(obs=obs[k], s_obs=s_obs, zz=zz[k], pooled=pooled,
                      share_pooled=sum(1 for s in pooled if s is not None and s > 0),
                      undef=sum(1 for s in pooled if s is None),
                      share={p: sum(1 for x in zz[k][p] if x is not None and x[0] > 0) for p in PAIRS})
    return res


def observed(pop):
    return evaluate(pop, [l.tok for l in pop.lines], {"obs": None})["obs"]


def shuffled_toks(pop, seed):
    """Tokens of a copy: mid words shuffled within each line, first and last fixed, slots keep their segment."""
    rnd = random.Random(seed)
    toks = []
    for ln in pop.lines:
        ws = ln.ws
        mid = [w[0] for w in ws[1:-1]]
        rnd.shuffle(mid)
        ws2 = [ws[0]] + [(m,) + ws[i + 1][1:] for i, m in enumerate(mid)] + [ws[-1]]
        toks.append(T.tokens_of(ws2, False))
    return toks


def quant(xs, q):
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


def fmt(x, nd=6):
    return "" if x is None else ("%." + str(nd) + "f") % x


def call_of(share):
    return "supported" if share > HI else "refuted" if share < LO else "mixed"


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = [l.rstrip("\r\n").split(",") for l in f]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def targets(out):
    return {r["pair"]: float(r["target"]) for r in read_csv(os.path.join(out, "zl3b_z.csv"))}


def calibrations(pop, tg):
    """Per arm and pair: (slope, intercept, mean, sd) from one reference shuffled copy."""
    toks = shuffled_toks(pop, "t1654:cal")
    rows, cal = [], {a: {} for a in ARMS}
    for arm in ARMS:
        for p in PAIRS:
            lp, c, ink, room = columns(pop, toks, p)
            xs = ink if arm == "ink" else room
            fA = sum(c) / len(c)
            r = T.calibrate(xs, fA, tg[p]) if min(sum(c), len(c) - sum(c)) >= MIN_CLASS else None
            if r is None:
                rows.append((arm, p, fmt(tg[p]), "", "", "", "", len(c), fmt(fA), "no"))
                continue
            cal[arm][p] = r
            rows.append((arm, p, fmt(tg[p]), fmt(r[0]), fmt(r[1]), fmt(r[2]), fmt(r[3]), len(c), fmt(fA), "yes"))
    return cal, rows


CAL_HEAD = ("arm", "pair", "target_z", "slope", "intercept", "mean", "sd", "tokens", "A_fraction", "reachable")


def read_cal(out):
    cal = {a: {} for a in ARMS}
    for r in read_csv(os.path.join(out, "calib.csv")):
        if r["reachable"] == "yes":
            cal[r["arm"]][r["pair"]] = (float(r["slope"]), float(r["intercept"]), float(r["mean"]), float(r["sd"]))
    return cal


def passes(arm, share):
    return share > HI if arm == "room" else share < LO


COPY_HEAD = ("arm", "copy", "S_obs", "share_pooled", "undefined") + tuple("share_" + p for p in PAIRS) \
    + tuple("z_ink_" + p for p in PAIRS) + tuple("z_room_" + p for p in PAIRS) + ("passed",)


def copy_row(arm, d, ev):
    ok = 0 if arm == "none" else int(passes(arm, ev["share_pooled"]) and ev["undef"] <= UNDEF_MAX * NBOOT)
    return (arm, d, fmt(ev["s_obs"]), ev["share_pooled"], ev["undef"]) + tuple(ev["share"][p] for p in PAIRS) \
        + tuple(fmt(ev["obs"][p][0]) for p in PAIRS) + tuple(fmt(ev["obs"][p][1]) for p in PAIRS) + (ok,)


def run_copies(pop, n, tag, cal):
    """One shuffled copy per index, scored with each planted arm and unplanted; same bootstrap rows."""
    rows = []
    for d in range(n):
        toks = shuffled_toks(pop, "t1654:%s:%d" % (tag, d))
        specs = {arm: (arm, cal[arm], "t1654:%s:%s:%d" % (tag, arm, d)) for arm in ARMS}
        specs["none"] = None
        evs = evaluate(pop, toks, specs)
        for arm in ARMS + ("none",):
            rows.append(copy_row(arm, d, evs[arm]))
        print(tag, d, [r[3] for r in rows[-3:]], flush=True)
    return rows


def summarize(rows, arms):
    res = {}
    for arm in arms:
        sub = [r for r in rows if r[0] == arm]
        res[arm] = (sum(r[-1] for r in sub), len(sub))
    return res


def gc_pop(dl, **kw):
    lines = read_gc(dl, **kw)
    return Pop(lines)


def abstain_counts(pop):
    bad = []
    for p in PAIRS:
        nA = sum(1 for l in pop.lines for t in l.tok[p] if t[0])
        nB = sum(len(l.tok[p]) for l in pop.lines) - nA
        if min(nA, nB) < MIN_CLASS:
            bad.append((p, nA, nB))
    return bad


def forecast_cmd(dl, out):
    pop = gc_pop(dl)
    tg = targets(out)
    cal, rows = calibrations(pop, tg)
    T.write_csv(os.path.join(out, "calib.csv"), CAL_HEAD, rows)
    if any(len(cal[a]) < 3 for a in ARMS) or abstain_counts(pop):
        with open(os.path.join(out, "forecast.txt"), "w", newline="\n") as f:
            f.write("control-failed (calibration or class size)\n")
        print("control-failed")
        return
    crow = run_copies(pop, NFORE, "pow", cal)
    T.write_csv(os.path.join(out, "forecast_copies.csv"), COPY_HEAD, crow)
    res = summarize(crow, ARMS)
    ok = all(res[a][0] >= POWER_BAR * res[a][1] for a in ARMS)
    with open(os.path.join(out, "forecast.txt"), "w", newline="\n") as f:
        for a in ARMS:
            f.write("%s %d/%d %.3f\n" % (a, res[a][0], res[a][1], res[a][0] / res[a][1]))
        f.write("forecast %s\n" % ("passes" if ok else "control-failed"))
    print(res, "passes" if ok else "control-failed")


def control_cmd(dl, out):
    with open(os.path.join(out, "forecast.txt")) as f:
        if "forecast passes" not in f.read():
            raise SystemExit("forecast did not pass")
    pop = gc_pop(dl)
    cal = read_cal(out)
    crow = run_copies(pop, NCTL, "ctl", cal)
    T.write_csv(os.path.join(out, "control_copies.csv"), COPY_HEAD, crow)
    res = summarize(crow, ARMS)
    ok = all(res[a][0] >= PASS_CTL for a in ARMS)
    sub = [r for r in crow if r[0] == "none"]
    base_hi = sum(1 for r in sub if r[3] > HI)
    base_lo = sum(1 for r in sub if r[3] < LO)
    with open(os.path.join(out, "control.txt"), "w", newline="\n") as f:
        for a in ARMS:
            f.write("%s %d/%d\n" % (a, res[a][0], res[a][1]))
        f.write("unplanted above_%d %d below_%d %d of %d\n" % (HI, base_hi, LO, base_lo, len(sub)))
        f.write("control %s\n" % ("passes" if ok else "control-failed"))
    print(res, "passes" if ok else "control-failed")


def score_rows(tag, pop, ev):
    rows = []
    for p in PAIRS:
        zi, zr, nA, nB = ev["obs"][p]
        zl = [x[0] for x in ev["zz"][p] if x is not None]
        rows.append((tag, p, nA, nB, fmt(zi), fmt(zr), fmt(zr - zi) if zi is not None and zr is not None else "",
                     fmt(quant(zl, 0.025)) if zl else "", fmt(quant(zl, 0.975)) if zl else "",
                     ev["share"][p], call_of(ev["share"][p])))
    sl = [s for s in ev["pooled"] if s is not None]
    rows.append((tag, "pooled", sum(ev["obs"][p][2] for p in PAIRS), sum(ev["obs"][p][3] for p in PAIRS), "", "",
                 fmt(ev["s_obs"]), fmt(quant(sl, 0.025)) if sl else "", fmt(quant(sl, 0.975)) if sl else "",
                 ev["share_pooled"], call_of(ev["share_pooled"])))
    return rows


SCORE_HEAD = ("population", "pair", "nA", "nB", "z_ink", "z_room", "room_minus_ink", "q025", "q975",
              "above_0_of_1000", "call")


def sub_pop(lines, pred):
    return [l for l in lines if pred(l)]


def score_cmd(dl, out):
    for fn, key in (("forecast.txt", "forecast passes"), ("control.txt", "control passes")):
        with open(os.path.join(out, fn)) as f:
            if key not in f.read():
                with open(os.path.join(out, "verdict.txt"), "w", newline="\n") as g:
                    g.write("control-failed\n")
                print("control-failed: scored part not run")
                return
    main_lines = read_gc(dl)
    pop = Pop(main_lines)
    bad = abstain_counts(pop)
    ev = observed(pop)
    rows = score_rows("GC2a", pop, ev)
    if bad or ev["undef"] > UNDEF_MAX * NBOOT:
        verdict = "undecided"
    else:
        verdict = call_of(ev["share_pooled"])
    split = []
    for tag, pred in (("GC2a_Currier_A", lambda l: l.lang == "A"), ("GC2a_Currier_B", lambda l: l.lang == "B"),
                      ("GC2a_ends_at_drawing", lambda l: l.gap), ("GC2a_ends_at_margin", lambda l: not l.gap)):
        lines = sub_pop(main_lines, pred)
        sp = Pop(lines)
        split += score_rows(tag, sp, observed(sp))
    var = []
    for tag, kw in (("GC2a_t1607_lines", dict(locators="@+", minw=4)), ("GC2a_bang_kept", dict(keep_bang=True))):
        vp = Pop(read_gc(dl, **kw))
        var += score_rows(tag, vp, observed(vp))
    it_lines = read_it2a(dl)
    ip = Pop(it_lines)
    ex = score_rows("IT2a_exploratory", ip, observed(ip))
    for tag, pred in (("IT2a_Currier_A", lambda l: l.lang == "A"), ("IT2a_Currier_B", lambda l: l.lang == "B"),
                      ("IT2a_ends_at_drawing", lambda l: l.gap), ("IT2a_ends_at_margin", lambda l: not l.gap)):
        sp = Pop(sub_pop(it_lines, pred))
        ex += score_rows(tag, sp, observed(sp))
    T.write_csv(os.path.join(out, "score_baseline.csv"),
                ("pair", "unplanted_copies", "baseline_mean_room_minus_ink", "observed_room_minus_ink",
                 "bootstraps_above_baseline_or_copies_at_or_above_observed"), baseline_rows(out, ev))
    T.write_csv(os.path.join(out, "score.csv"), SCORE_HEAD, rows)
    T.write_csv(os.path.join(out, "score_splits.csv"), SCORE_HEAD, split)
    T.write_csv(os.path.join(out, "score_variants.csv"), SCORE_HEAD, var)
    T.write_csv(os.path.join(out, "score_it2a.csv"), SCORE_HEAD, ex)
    with open(os.path.join(out, "verdict.txt"), "w", newline="\n") as f:
        f.write("%s\n" % verdict)
        f.write("pooled above 0 in %d of 1000 (undefined %d)\n" % (ev["share_pooled"], ev["undef"]))
        for p in PAIRS:
            f.write("%s %d %s\n" % (p, ev["share"][p], call_of(ev["share"][p])))
        for b in bad:
            f.write("class under %d tokens: %s %d %d\n" % (MIN_CLASS, b[0], b[1], b[2]))
    print("verdict:", verdict, ev["share_pooled"])


def baseline_rows(out, ev):
    """Reported reading: the observed values against the mean of the 100 unplanted shuffled copies."""
    rows = [r for r in read_csv(os.path.join(out, "forecast_copies.csv")) if r["arm"] == "none"]
    res = []
    for p in PAIRS:
        base = sum(float(r["z_room_" + p]) - float(r["z_ink_" + p]) for r in rows) / len(rows)
        zi, zr = ev["obs"][p][:2]
        above = sum(1 for x in ev["zz"][p] if x is not None and x[0] > base)
        res.append((p, len(rows), fmt(base), fmt(zr - zi), above))
    sb = [float(r["S_obs"]) for r in rows]
    base = sum(sb) / len(sb)
    above = sum(1 for s in ev["pooled"] if s is not None and s > base)
    res.append(("pooled", len(rows), fmt(base), fmt(ev["s_obs"]), above))
    res.append(("pooled_rank", len(rows), "", fmt(ev["s_obs"]), sum(1 for x in sb if x >= ev["s_obs"])))
    return res


def counts_cmd(dl):
    pop = gc_pop(dl)
    print("GC2a lines", pop.L, "gap lines", sum(1 for l in pop.lines if l.gap))
    for p in PAIRS:
        nA = sum(1 for l in pop.lines for t in l.tok[p] if t[0])
        nB = sum(len(l.tok[p]) for l in pop.lines) - nA
        print(p, "token lines", len(pop.idx[p]), "A", nA, "B", nB)


def check_cmd(dl):
    mine = read_it2a(dl)
    ref = T.read_lines(os.path.join(dl, IT2A))
    assert len(mine) == len(ref), (len(mine), len(ref))
    for a, b in zip(mine, ref):
        assert a.tok == b[2] and a.lang == b[1] and a.page == b[0]
    pop = Pop(mine)
    ev = observed(pop)
    sc = {}
    base = os.path.join(HERE, "..", "results", "t1610", "score.csv")
    for r in read_csv(base):
        if r["population"] == "IT2a":
            sc[(r["pair"], r["variable"])] = float(r["z"])
    for p in PAIRS:
        zi, zr = ev["obs"][p][:2]
        assert abs(zi - sc[(p, "ink")]) < 5e-7 and abs(zr - sc[(p, "room")]) < 5e-7, (p, zi, zr)
    print("check ok: IT2a tokens and z match T1610 for", len(mine), "lines")


def time_cmd(dl):
    lines = read_it2a(dl)
    pop = Pop(lines)
    t0 = time.time()
    toks = shuffled_toks(pop, "t1654:time")
    t1 = time.time()
    cal, _ = calibrations(pop, {"chsh": .2573, "oqo": .1209, "tk": .2234})
    t2 = time.time()
    specs = {arm: (arm, cal[arm], "t1654:time:" + arm) for arm in ARMS}
    specs["none"] = None
    evs = evaluate(pop, toks, specs)
    t3 = time.time()
    print("lines", pop.L, "copy %.2fs, calibrate %.2fs, evaluate 3 arms %.2fs" % (t1 - t0, t2 - t1, t3 - t2))
    for k, ev in evs.items():
        print(k, "S", fmt(ev["s_obs"]), "share", ev["share_pooled"], ev["share"],
              ["%s ink %s room %s" % (p, fmt(ev["obs"][p][0], 3), fmt(ev["obs"][p][1], 3)) for p in PAIRS])


def selftest():
    table = {"c": "c", "h": "h", "s": "s", "q": "q", "o": "o", "x": "x", "k": "k", "t": "t", "@100;": "ch"}
    ws = render_words("chx.sh?.oxo,@100;o.qo.k!x.kt", table)
    assert [w[0] for w in ws] == ["chx", "oxo", "cho", "qo", "kt"], ws
    assert [w[0] for w in render_words("sh.k!x", table, True)] == ["sh"]
    ws = [(w, 0, False) for w in ("xx", "cha", "sha", "cha", "yy")]
    t = T.tokens_of(ws, False)["chsh"]
    assert t[0][:2] == (1, 2) and t[0][3] == -(3 + 3 + 2), t
    assert t[1][1] == 5 and t[1][3] == -(3 + 2)
    lp, ink, room = [0, 0, 0], [2, 5, 7], [-8, -5, -2]
    v = all_sums(1, lp, ink, room)
    assert [x[0] for x in v] == [3, 14, 4 + 25 + 49, -15, 64 + 25 + 4]
    w = sums_of(1, lp, [1, 0, 1], ink, room)
    assert [x[0] for x in w] == [2, 9, -10]
    print("selftest ok")


def main():
    T.lower_priority()
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "check":
        check_cmd(sys.argv[2])
    elif cmd == "time":
        time_cmd(sys.argv[2])
    elif cmd == "counts":
        counts_cmd(sys.argv[2])
    elif cmd == "forecast":
        forecast_cmd(sys.argv[2], sys.argv[3])
    elif cmd == "control":
        control_cmd(sys.argv[2], sys.argv[3])
    elif cmd == "score":
        score_cmd(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

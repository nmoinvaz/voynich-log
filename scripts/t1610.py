#!/usr/bin/env python3
"""T1610: does the line drift follow ink, seg, room or rel? Standard library only.

  t1610.py zl3b DL OUT          ZL3b z per pair and variable (control targets), token counts
  t1610.py time DL              time 20 bootstraps on ZL3b
  t1610.py control DL OUT       positive control on IT2a (and unscored negative control)
  t1610.py score DL OUT         IT2a ranking, groups, variants, ZL3b ranking, verdict
"""
import math
import os
import random
import re
import sys
import time
from operator import mul

PAIRS = ("chsh", "oqo", "tk")
VARS = ("ink", "seg", "room", "rel")
NBOOT = 1000
BOOT_SEED = 1610
NDRAW = 20
WIN_SCORE = 0.95
WIN_CONTROL = 0.90
PASS_DRAWS = 18
MIN_CLASS = 200
IT2A = "IT2a-n.txt"
ZL3B = "ZL3b-n.txt"

PAGE = re.compile(r"^<(f[^.>,]+)>\s+<!\s*(.*)>")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+)(?:;[^,>]*)?,([@+=*]P)[^>]*>\s*(.*)$")


def lower_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def clean(text):
    t = re.sub(r"<[%$]>|<![^>]*>|<@[^>]*>", "", text)
    t = t.replace("<~>", "")
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"<[^>]*>", lambda m: m.group(0) if m.group(0) == "<->" else "", t)
    return t.replace(",", ".")


def words_of(text, hold):
    """(word, segment, unreadable) per word; unreadable words only kept when hold is set."""
    out = []
    for si, seg in enumerate(clean(text).split("<->")):
        for w in seg.split("."):
            if not w:
                continue
            w = re.sub(r"[{}']", "", w)
            w = re.sub(r"@\d+;", "#", w)
            bad = "?" in w or "!" in w
            if bad and not hold:
                continue
            out.append((w, si, bad))
    return out


def classify(pair, w):
    if pair == "chsh":
        return 1 if w.startswith("ch") else 0 if w.startswith("sh") else None
    if pair == "oqo":
        return 1 if w.startswith("o") else 0 if w.startswith("qo") else None
    t, k = "t" in w, "k" in w
    return 1 if t and not k else 0 if k and not t else None


def tokens_of(ws, spaces):
    """Per pair, [(isA, ink, seg, -room, rel)] for the words between the first and last."""
    n = len(ws)
    res = {p: [] for p in PAIRS}
    if n < 3:
        return res
    lens = [len(w) for w, _, _ in ws]
    for i in range(1, n - 1):
        w, s, bad = ws[i]
        if bad:
            continue
        a = i
        while a > 0 and ws[a - 1][1] == s:
            a -= 1
        b = i
        while b < n - 1 and ws[b + 1][1] == s:
            b += 1
        ink = sum(lens[:i]) + (i if spaces else 0)
        seg = sum(lens[a:i]) + ((i - a) if spaces else 0)
        room = sum(lens[i + 1:b + 1]) + ((b - i) if spaces else 0)
        v = (ink, seg, -room, i / (n - 1))
        for p in PAIRS:
            c = classify(p, w)
            if c is not None:
                res[p].append((c,) + v)
    return res


def read_lines(path, hold=False, spaces=False):
    """Population: paragraph lines with at least 3 words. Each is (page, language, tokens)."""
    lines = []
    lang = "?"
    page = ""
    with open(path, encoding="latin-1", newline="") as f:
        for raw in f:
            ln = raw.rstrip("\r\n")
            if ln.startswith("#"):
                continue
            m = PAGE.match(ln)
            if m:
                page = m.group(1)
                mm = re.search(r"\$L=(\S)", m.group(2))
                lang = mm.group(1) if mm else "?"
                continue
            m = LOCUS.match(ln)
            if not m:
                continue
            ws = words_of(m.group(4), hold)
            if len(ws) < 3:
                continue
            lines.append((page, lang, tokens_of(ws, spaces)))
    return lines


class PairData:
    """Tokens of one pair over a population, with the line each belongs to."""

    def __init__(self, lines, pair):
        self.idx = [i for i, l in enumerate(lines) if l[2][pair]]
        pos = {li: k for k, li in enumerate(self.idx)}
        self.lpos, self.vals, self.labs = [], [], []
        for li in self.idx:
            for t in lines[li][2][pair]:
                self.lpos.append(pos[li])
                self.vals.append(t[1:])
                self.labs.append(t[0])
        self.n = len(self.lpos)
        self.nA = sum(self.labs)
        self.nB = self.n - self.nA

    def vectors(self, labs):
        m = len(self.idx)
        vec = [[0.0] * m for _ in range(18)]
        for p, v, a in zip(self.lpos, self.vals, labs):
            if a:
                vec[0][p] += 1
                o = 2
            else:
                vec[1][p] += 1
                o = 4
            for k in range(4):
                x = v[k]
                vec[o + 4 * k][p] += x
                vec[o + 1 + 4 * k][p] += x * x
        return vec


def zval(nA, nB, SA, SSA, SB, SSB):
    if nA < 2 or nB < 2:
        return None
    ssw = (SSA - SA * SA / nA) + (SSB - SB * SB / nB)
    if ssw <= 0:
        return None
    return (SA / nA - SB / nB) / math.sqrt(ssw / (nA + nB - 2))


def zs_from(d):
    return [zval(d[0], d[1], *d[2 + 4 * k:6 + 4 * k]) for k in range(4)]


def observed_z(vec):
    return zs_from([sum(v) for v in vec])


def make_boots(L, nboot, seed):
    rnd = random.Random(seed)
    rows = []
    for _ in range(nboot):
        m = [0] * L
        for _ in range(L):
            m[int(rnd.random() * L)] += 1
        rows.append(m)
    return rows


def restrict(rows, idx):
    return [[m[i] for i in idx] for m in rows]


def boot_wins(rows, vec, keep=False):
    """Bootstrap wins per variable (a unique largest z) and, with keep, the z lists."""
    wins = [0] * 4
    zl = [[] for _ in range(4)]
    for row in rows:
        zs = zs_from([sum(map(mul, row, v)) for v in vec])
        if None in zs:
            continue
        best = max(zs)
        if zs.count(best) == 1:
            wins[zs.index(best)] += 1
        if keep:
            for k in range(4):
                zl[k].append(zs[k])
    return wins, zl


def quant(xs, q):
    s = sorted(xs)
    return s[min(len(s) - 1, int(q * len(s)))]


def fmt(x):
    return "" if x is None else "%.6f" % x


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(",".join(header) + "\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = [l.rstrip("\n").split(",") for l in f]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def sigmoid(x):
    if x >= 0:
        return 1 / (1 + math.exp(-x))
    e = math.exp(x)
    return e / (1 + e)


def calibrate(vs, fA, target):
    """Slope b and intercept a so that a logistic in v keeps fraction fA and has expected z = target."""
    n = len(vs)
    mean = sum(vs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in vs) / n)
    cnt = {}
    for x in vs:
        cnt[x] = cnt.get(x, 0) + 1
    pts = [((x - mean) / sd, x, c) for x, c in sorted(cnt.items())]

    def intercept(b):
        lo, hi = -40.0, 40.0
        for _ in range(45):
            a = (lo + hi) / 2
            s = sum(c * sigmoid(a + b * u) for u, _, c in pts)
            if s > fA * n:
                hi = a
            else:
                lo = a
        return (lo + hi) / 2

    def ez(b):
        a = intercept(b)
        wa = wb = sa = sb = qa = qb = 0.0
        for u, x, c in pts:
            p = sigmoid(a + b * u)
            wa += c * p
            wb += c * (1 - p)
            sa += c * p * x
            sb += c * (1 - p) * x
            qa += c * p * x * x
            qb += c * (1 - p) * x * x
        ma, mb = sa / wa, sb / wb
        pooled = (qa - wa * ma * ma + qb - wb * mb * mb) / n
        return (ma - mb) / math.sqrt(pooled), a

    lo, hi = 0.0, 15.0
    if ez(hi)[0] < target:
        return None
    for _ in range(45):
        b = (lo + hi) / 2
        if ez(b)[0] < target:
            lo = b
        else:
            hi = b
    b = (lo + hi) / 2
    return b, intercept(b), mean, sd


def load_pairs(lines):
    return {p: PairData(lines, p) for p in PAIRS}


def zl3b_cmd(dl, out):
    lines = read_lines(os.path.join(dl, ZL3B))
    pds = load_pairs(lines)
    rows, trows = [], []
    for p in PAIRS:
        pd = pds[p]
        z = observed_z(pd.vectors(pd.labs))
        trows.append((p, len(lines), len(pd.idx), pd.nA, pd.nB))
        rows.append((p, pd.nA, pd.nB) + tuple(fmt(x) for x in z) + (fmt(max(z)),))
    write_csv(os.path.join(out, "zl3b_z.csv"), ("pair", "nA", "nB") + VARS + ("target",), rows)
    write_csv(os.path.join(out, "tokens_zl3b.csv"), ("pair", "lines", "token_lines", "nA", "nB"), trows)


def time_cmd(dl):
    lines = read_lines(os.path.join(dl, ZL3B))
    t0 = time.time()
    rows = make_boots(len(lines), 20, BOOT_SEED)
    t1 = time.time()
    pd = PairData(lines, "chsh")
    vec = pd.vectors(pd.labs)
    r = restrict(rows, pd.idx)
    t2 = time.time()
    boot_wins(r, vec)
    t3 = time.time()
    print("lines %d, token lines %d, tokens %d" % (len(lines), len(pd.idx), pd.n))
    print("20 bootstrap draws %.2fs; 20 stat evaluations %.2fs" % (t1 - t0, t3 - t2))
    print("estimate per 1000: draws %.1fs, one z-set %.1fs" % ((t1 - t0) * 50, (t3 - t2) * 50))


def control_cmd(dl, out):
    zl = {r["pair"]: float(r["target"]) for r in read_csv(os.path.join(out, "zl3b_z.csv"))}
    lines = read_lines(os.path.join(dl, IT2A))
    pds = load_pairs(lines)
    boots = make_boots(len(lines), NBOOT, BOOT_SEED)
    crow, drow, nrow, trow = [], [], [], []
    for p in PAIRS:
        pd = pds[p]
        rows = restrict(boots, pd.idx)
        fA = pd.nA / pd.n
        trow.append((p, len(lines), len(pd.idx), pd.nA, pd.nB))
        for k, var in enumerate(VARS):
            vs = [v[k] for v in pd.vals]
            cal = calibrate(vs, fA, zl[p]) if min(pd.nA, pd.nB) >= MIN_CLASS else None
            if cal is None:
                crow.append((p, var, fmt(zl[p]), "", "", pd.n, fmt(fA), 0, "", "no"))
                continue
            b, a, mean, sd = cal
            probs = [sigmoid(a + b * (x - mean) / sd) for x in vs]
            npass, realized = 0, []
            for d in range(NDRAW):
                rnd = random.Random("t1610:ctl:%s:%s:%d" % (p, var, d))
                labs = [1 if rnd.random() < q else 0 for q in probs]
                vec = pd.vectors(labs)
                wins, _ = boot_wins(rows, vec)
                z = observed_z(vec)
                ok = wins[k] >= WIN_CONTROL * NBOOT
                npass += ok
                realized.append(z[k])
                drow.append((p, var, d, sum(labs)) + tuple(fmt(x) for x in z) + tuple(wins) + (int(ok),))
            crow.append((p, var, fmt(zl[p]), fmt(b), fmt(a), pd.n, fmt(fA), npass,
                         fmt(sum(realized) / NDRAW), "yes" if npass >= PASS_DRAWS else "no"))
            print(p, var, "pass %d/%d" % (npass, NDRAW), flush=True)
        for d in range(NDRAW):
            rnd = random.Random("t1610:null:%s:%d" % (p, d))
            labs = [1 if rnd.random() < fA else 0 for _ in range(pd.n)]
            vec = pd.vectors(labs)
            wins, _ = boot_wins(rows, vec)
            z = observed_z(vec)
            nrow.append((p, d, sum(labs)) + tuple(fmt(x) for x in z) + tuple(wins)
                        + (int(max(wins) >= WIN_SCORE * NBOOT),))
    write_csv(os.path.join(out, "tokens_it2a.csv"), ("pair", "lines", "token_lines", "nA", "nB"), trow)
    write_csv(os.path.join(out, "control.csv"),
              ("pair", "variable", "target_z", "slope", "intercept", "tokens", "A_fraction",
               "draws_passed", "mean_realized_z", "eligible"), crow)
    write_csv(os.path.join(out, "control_draws.csv"),
              ("pair", "variable", "draw", "nA") + tuple("z_" + v for v in VARS)
              + tuple("wins_" + v for v in VARS) + ("passed",), drow)
    write_csv(os.path.join(out, "control_null.csv"),
              ("pair", "draw", "nA") + tuple("z_" + v for v in VARS)
              + tuple("wins_" + v for v in VARS) + ("false_winner",), nrow)
    gate = gate_of(crow)
    with open(os.path.join(out, "gate.txt"), "w", newline="\n") as f:
        f.write(gate + "\n")
    print("gate:", gate)


def eligible_of(ctl):
    el = {p: [] for p in PAIRS}
    for r in ctl:
        if r["eligible"] == "yes":
            el[r["pair"]].append(r["variable"])
    return el


def gate_of(crow):
    el = {p: [] for p in PAIRS}
    for r in crow:
        if r[-1] == "yes":
            el[r[0]].append(r[1])
    n = sum(1 for p in PAIRS if el[p])
    return ("passes (%d pairs can have a winner)" % n) if n >= 2 else "control-failed (%d pairs can have a winner)" % n


def rank(lines, el, tag, keep_ci=False):
    """Observed z, bootstrap wins and winner per pair for one population."""
    boots = make_boots(len(lines), NBOOT, BOOT_SEED)
    rows_out, winners = [], {}
    for p in PAIRS:
        pd = PairData(lines, p)
        vec = pd.vectors(pd.labs)
        z = observed_z(vec)
        wins, zl = boot_wins(restrict(boots, pd.idx), vec, keep=True)
        win = None
        for k, var in enumerate(VARS):
            if wins[k] >= WIN_SCORE * NBOOT and var in el[p]:
                win = var
        winners[p] = win
        for k, var in enumerate(VARS):
            rows_out.append((tag, p, var, pd.nA, pd.nB, fmt(z[k]), fmt(quant(zl[k], 0.025)) if zl[k] else "",
                             fmt(quant(zl[k], 0.975)) if zl[k] else "", wins[k],
                             "yes" if var in el[p] else "no", "WIN" if win == var else ""))
    return rows_out, winners


def verdict_of(winners):
    phys = sum(1 for p in PAIRS if winners[p] in ("ink", "seg", "room"))
    rel = sum(1 for p in PAIRS if winners[p] == "rel")
    if phys >= 2:
        return "supported"
    if rel >= 2:
        return "refuted"
    return "mixed"


def score_cmd(dl, out):
    ctl = read_csv(os.path.join(out, "control.csv"))
    el = eligible_of(ctl)
    npairs = sum(1 for p in PAIRS if el[p])
    if npairs < 2:
        with open(os.path.join(out, "verdict.txt"), "w", newline="\n") as f:
            f.write("control-failed\n")
        print("control-failed: scored part not run")
        return
    path = os.path.join(dl, IT2A)
    head = ("population", "pair", "variable", "nA", "nB", "z", "z_q025", "z_q975", "boot_wins",
            "can_win", "result")
    lines = read_lines(path)
    main, winners = rank(lines, el, "IT2a")
    write_csv(os.path.join(out, "score.csv"), head, main)
    groups = []
    for g in ("A", "B"):
        sub = [l for l in lines if l[1] == g]
        r, _ = rank(sub, el, "IT2a_Currier_" + g)
        groups += r
    write_csv(os.path.join(out, "score_groups.csv"), head, groups)
    var = []
    for tag, kw in (("IT2a_spaces_count", dict(spaces=True)), ("IT2a_unreadable_hold_place", dict(hold=True))):
        r, _ = rank(read_lines(path, **kw), el, tag)
        var += r
    write_csv(os.path.join(out, "score_variants.csv"), head, var)
    zr, _ = rank(read_lines(os.path.join(dl, ZL3B)), el, "ZL3b_exploratory")
    write_csv(os.path.join(out, "score_zl3b.csv"), head, zr)
    v = verdict_of(winners)
    with open(os.path.join(out, "verdict.txt"), "w", newline="\n") as f:
        f.write("%s\n" % v)
        for p in PAIRS:
            f.write("%s %s\n" % (p, winners[p] or "none"))
    print("verdict:", v, winners)


def selftest():
    ws = words_of("kchsy.chadaiin.ol<->oltchey.char.cfhar.am", False)
    assert [w for w, _, _ in ws] == ["kchsy", "chadaiin", "ol", "oltchey", "char", "cfhar", "am"]
    assert [s for _, s, _ in ws] == [0, 0, 0, 1, 1, 1, 1]
    t = tokens_of(ws, False)
    # chadaiin: ink 5, seg 5, room 2 (ol), rel 1/6
    assert t["chsh"][0] == (1, 5, 5, -2, 1 / 6)
    # oltchey: seg start, seg 0, ink 15, room 5+5+2 = 12
    o = t["oqo"][1]
    assert o[0] == 1 and o[1] == 5 + 8 + 2 and o[2] == 0 and o[3] == -(4 + 5 + 2)
    ws = words_of("ab?c.sh<->sh.ch[y:?]x,o{c'y}.@123;a.zz", False)
    assert [w for w, _, _ in ws] == ["sh", "sh", "chyx", "ocy", "#a", "zz"]
    assert [w for w, _, _ in words_of("a.b?.c", True)] == ["a", "b?", "c"]
    assert clean("<%>a<~>b.c<!x>.d<@H=2>") == "ab.c.d"
    z = zval(2, 2, 4.0, 10.0, 2.0, 2.0)
    assert z is not None
    print("selftest ok")


def main():
    lower_priority()
    cmd = sys.argv[1]
    if cmd == "selftest":
        selftest()
    elif cmd == "zl3b":
        zl3b_cmd(sys.argv[2], sys.argv[3])
    elif cmd == "time":
        time_cmd(sys.argv[2])
    elif cmd == "control":
        control_cmd(sys.argv[2], sys.argv[3])
    elif cmd == "score":
        score_cmd(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

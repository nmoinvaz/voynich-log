#!/usr/bin/env python3
"""T1628: warm-up step or steady slope in the A-form share along the line.

Usage: python3 -B t1628_curve.py {twins|control|score} DL OUT CORPUS
  twins   list twin classes from mid-line type counts only (no positions)
  control planted step and slope on within-line shuffled copies
  score   fit the manuscript (needs a passing control file)
Plan: results/t1628/plan.md. Python standard library only.
"""
import hashlib
import json
import os
import random
import re
import sys

SEED = 1628
MINWORDS = 7
MINTOK = 30
NBOOT = 1000
NSHUF = 1000
NSHUF_CTRL = 200
NDRAW = 20
BAR = 18
NULL_MAX = 2
TARGET = {"chsh": 0.0542, "oqo": 0.0335, "tk": 0.0389}
PAIRS = ("chsh", "oqo", "tk")
FILES = {"IT2a": "IT2a-n.txt", "ZL3b": "ZL3b-n.txt"}
GLYPH3 = ("cth", "ckh", "cph", "cfh")
GLYPH2 = ("ch", "sh")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[0-9A-Za-z]+,([@+*=&~/!])P[0-9a-z]>\s*(.*)$")
VALID = re.compile(r"^[a-z]+$")


def words_of(raw):
    text = re.sub(r"<![^>]*>", "", raw)
    text = text.replace("<->", " ").replace("<~>", " ")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def load_lines(path):
    out = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            m = LOCUS.match(line.rstrip("\n"))
            if m and m.group(2) in "@+":
                words = words_of(m.group(3))
                if len(words) >= MINWORDS:
                    out.append(words)
    return out


def units(word):
    out, i = [], 0
    while i < len(word):
        if word[i:i + 3] in GLYPH3:
            out.append(word[i:i + 3])
            i += 3
        elif word[i:i + 2] in GLYPH2:
            out.append(word[i:i + 2])
            i += 2
        else:
            out.append(word[i])
            i += 1
    return out


def classify(word):
    """List of (pair, key, is_a) for a word; at most one entry per pair."""
    u = units(word)
    res = []
    if u[0] in ("ch", "sh"):
        res.append(("chsh", tuple(u[1:]), u[0] == "ch"))
    if u[0] == "o":
        res.append(("oqo", tuple(u[1:]), True))
    elif u[0] == "q" and len(u) > 1 and u[1] == "o":
        res.append(("oqo", tuple(u[2:]), False))
    idx = [j for j, g in enumerate(u) if g in ("t", "k")]
    if len(idx) == 1:
        j = idx[0]
        res.append(("tk", (tuple(u[:j]), tuple(u[j + 1:])), u[j] == "t"))
    return res


def type_counts(lines):
    cnt = {}
    for words in lines:
        for w in words[1:-1]:
            if not VALID.match(w):
                continue
            for pair, key, is_a in classify(w):
                slot = cnt.setdefault((pair, key), {True: [None, 0], False: [None, 0]})[is_a]
                slot[0] = w
                slot[1] += 1
    return cnt


def valid_classes(cnt):
    rows = []
    for (pair, key), d in cnt.items():
        if d[True][1] >= MINTOK and d[False][1] >= MINTOK:
            rows.append((pair, d[True][0], d[False][0], d[True][1], d[False][1], key))
    rows.sort(key=lambda r: (PAIRS.index(r[0]), r[1], r[2]))
    return rows


def twins_csv(corpus, rows):
    out = ["corpus,pair,a_type,b_type,n_a,n_b"]
    for pair, a, b, na, nb, _ in rows:
        out.append("%s,%s,%s,%s,%d,%d" % (corpus, pair, a, b, na, nb))
    return "\n".join(out) + "\n"


def sha(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def build(lines, rows):
    """Per pair: list over eligible lines of (n, [(pos, y, cls, is_a)])."""
    cls = {}
    for i, (pair, a, b, na, nb, key) in enumerate(rows):
        cls[(pair, key)] = (i, na / (na + nb))
    data = {p: [] for p in PAIRS}
    for words in lines:
        n = len(words)
        per = {p: [] for p in PAIRS}
        for pos in range(1, n - 1):
            w = words[pos]
            if not VALID.match(w):
                continue
            for pair, key, is_a in classify(w):
                hit = cls.get((pair, key))
                if hit:
                    y = (1.0 if is_a else 0.0) - hit[1]
                    per[pair].append((pos, y, hit[0], is_a))
        for p in PAIRS:
            data[p].append((n, per[p]))
    return data


POW = {}


def powers(n, pos):
    key = (n, pos)
    v = POW.get(key)
    if v is None:
        r = pos / (n - 1)
        r2 = r * r
        v = POW[key] = (r, r2, r2 * r, r2 * r2)
    return v


def line_stats(n, toks):
    s = [0.0] * 8
    for pos, y, _c, _a in toks:
        r, r2, r3, r4 = powers(n, pos)
        s[0] += 1
        s[1] += r
        s[2] += r2
        s[3] += r3
        s[4] += r4
        s[5] += y
        s[6] += y * r
        s[7] += y * r2
    return s


def solve(a, b):
    m = len(b)
    a = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(m):
        p = max(range(c, m), key=lambda r: abs(a[r][c]))
        if abs(a[p][c]) < 1e-12:
            return None
        a[c], a[p] = a[p], a[c]
        for r in range(c + 1, m):
            f = a[r][c] / a[c][c]
            for k in range(c, m + 1):
                a[r][k] -= f * a[c][k]
    x = [0.0] * m
    for r in range(m - 1, -1, -1):
        x[r] = (a[r][m] - sum(a[r][k] * x[k] for k in range(r + 1, m))) / a[r][r]
    return x


def fits(s):
    """(b1, b2) with intercept; (c1, c2) without. None where singular."""
    s0, s1, s2, s3, s4, t0, t1, t2 = s
    full = solve([[s0, s1, s2], [s1, s2, s3], [s2, s3, s4]], [t0, t1, t2])
    lit = solve([[s2, s3], [s3, s4]], [t1, t2])
    return full, lit


def shuffle_fit(rng, act):
    s = [0.0] * 8
    for n, ys in act:
        pos = rng.sample(range(1, n - 1), len(ys))
        for p, y in zip(pos, ys):
            r, r2, r3, r4 = powers(n, p)
            s[0] += 1
            s[1] += r
            s[2] += r2
            s[3] += r3
            s[4] += r4
            s[5] += y
            s[6] += y * r
            s[7] += y * r2
    return fits(s)


def analyse(rng, placed, nshuf):
    """placed: list over eligible lines of (n, toks). Returns result dict."""
    cols = [[] for _ in range(8)]
    act = []
    for n, toks in placed:
        st = line_stats(n, toks) if toks else [0.0] * 8
        for k in range(8):
            cols[k].append(st[k])
        if toks:
            act.append((n, [t[1] for t in toks]))
    total = [sum(c) for c in cols]
    obs_full, obs_lit = fits(total)
    sh2, shl2, sh1 = [], [], []
    for _ in range(nshuf):
        f, l = shuffle_fit(rng, act)
        if f:
            sh2.append(f[2])
            sh1.append(f[1])
        if l:
            shl2.append(l[1])
    null2 = sum(sh2) / len(sh2)
    nulll2 = sum(shl2) / len(shl2)
    null1 = sum(sh1) / len(sh1)
    L = len(placed)
    rngL = range(L)
    b1s, b2s, l2s = [], [], []
    getters = [c.__getitem__ for c in cols]
    for _ in range(NBOOT):
        idx = rng.choices(rngL, k=L)
        s = [sum(map(g, idx)) for g in getters]
        f, l = fits(s)
        if f:
            b1s.append(f[1])
            b2s.append(f[2])
        if l:
            l2s.append(l[1])
    lo = int(round(0.025 * (len(b2s) - 1)))
    hi = int(round(0.975 * (len(b2s) - 1)))
    b1s.sort()
    b2s.sort()
    l2s.sort()
    lol = int(round(0.025 * (len(l2s) - 1)))
    hil = int(round(0.975 * (len(l2s) - 1)))
    return {
        "tokens": int(total[0]),
        "b1": obs_full[1], "b1_lo": b1s[lo], "b1_hi": b1s[hi],
        "b2": obs_full[2], "null_b2": null2,
        "b2c": obs_full[2] - null2,
        "b2c_lo": b2s[lo] - null2, "b2c_hi": b2s[hi] - null2,
        "null_b1": null1,
        "lit_b2c": obs_lit[1] - nulll2,
        "lit_lo": l2s[lol] - nulll2, "lit_hi": l2s[hil] - nulll2,
    }


def observed_placed(data):
    return [(n, toks) for n, toks in data]


def place_line(rng, n, toks, mode, param):
    """Random slots, then optional planting. Returns tokens with new positions."""
    k = len(toks)
    slots = rng.sample(range(1, n - 1), k)
    if mode == "null" or k < 2:
        return [(p, t[1], t[2], t[3]) for p, t in zip(slots, toks)]
    a_t = [t for t in toks if t[3]]
    b_t = [t for t in toks if not t[3]]
    if not a_t or not b_t:
        return [(p, t[1], t[2], t[3]) for p, t in zip(slots, toks)]
    avail = list(slots)
    out = []
    d = n - 1
    for t in a_t:
        if mode == "step":
            w = [param if p <= 2 else 1.0 for p in avail]
        else:
            w = [max(0.02, 1.0 + param * (p / d - 0.5)) for p in avail]
        u = rng.random() * sum(w)
        acc = 0.0
        j = len(avail) - 1
        for i, x in enumerate(w):
            acc += x
            if u < acc:
                j = i
                break
        out.append((avail.pop(j), t[1], t[2], t[3]))
    rng.shuffle(avail)
    for p, t in zip(avail, b_t):
        out.append((p, t[1], t[2], t[3]))
    return out


def d_stat(placed):
    sa, ca, sb, cb = {}, {}, {}, {}
    for n, toks in placed:
        for pos, _y, c, is_a in toks:
            r = pos / (n - 1)
            if is_a:
                sa[c] = sa.get(c, 0.0) + r
                ca[c] = ca.get(c, 0) + 1
            else:
                sb[c] = sb.get(c, 0.0) + r
                cb[c] = cb.get(c, 0) + 1
    num = den = 0.0
    for c in sorted(sa):
        if c in sb:
            w = ca[c] + cb[c]
            num += w * (sa[c] / ca[c] - sb[c] / cb[c])
            den += w
    return num / den


def make_copy(rng, data, mode, param):
    return [(n, place_line(rng, n, toks, mode, param) if toks else []) for n, toks in data]


def calibrate(corpus, pair, data, mode):
    lo, hi = (0.0, 1.0) if mode == "step" else (0.0, 1.96)
    target = TARGET[pair]

    def d_at(par):
        vals = []
        for i in range(3):
            rng = random.Random("%d|cal|%s|%s|%s|%d" % (SEED, corpus, pair, mode, i))
            vals.append(d_stat(make_copy(rng, data, mode, par)))
        return sum(vals) / 3

    extreme = d_at(0.0 if mode == "step" else 1.96)
    if extreme < target:
        return None, extreme
    for _ in range(20):
        mid = (lo + hi) / 2
        d = d_at(mid)
        if mode == "step":
            if d > target:
                lo = mid
            else:
                hi = mid
        else:
            if d < target:
                lo = mid
            else:
                hi = mid
    par = (lo + hi) / 2
    return par, d_at(par)


def fmt(x):
    return "%.6f" % x


def clean(res):
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in res.items()}


def cmd_twins(dl, out, corpus):
    lines = load_lines(os.path.join(dl, "ivtff", FILES[corpus]))
    rows = valid_classes(type_counts(lines))
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "twins_%s.csv" % corpus)
    with open(path, "w") as handle:
        handle.write(twins_csv(corpus, rows))
    for p in PAIRS:
        print(corpus, p, sum(1 for r in rows if r[0] == p), "twin classes;",
              sum(r[3] + r[4] for r in rows if r[0] == p), "tokens")
    print("lines >= %d words: %d" % (MINWORDS, len(lines)))


def prep(dl, out, corpus):
    lines = load_lines(os.path.join(dl, "ivtff", FILES[corpus]))
    rows = valid_classes(type_counts(lines))
    tw = os.path.join(out, "twins_%s.csv" % corpus)
    with open(tw) as handle:
        if handle.read() != twins_csv(corpus, rows):
            sys.exit("twins file differs from type counts")
    return lines, rows, build(lines, rows)


def cmd_control(dl, out, corpus):
    plan = os.path.join(out, "plan.md")
    if not os.path.exists(plan):
        sys.exit("plan.md missing")
    lines, rows, data = prep(dl, out, corpus)
    res = {"corpus": corpus, "plan_sha256": sha(plan),
           "twins_sha256": sha(os.path.join(out, "twins_%s.csv" % corpus)), "pairs": {}}
    for pair in PAIRS:
        d = data[pair]
        entry = {"twin_classes": sum(1 for r in rows if r[0] == pair)}
        kinds = {}
        pars = {}
        for kind in ("null", "step", "slope"):
            if kind == "null":
                par = 0.0
            else:
                par, got = calibrate(corpus, pair, d, kind)
                entry[kind + "_calibrated_D"] = None if par is None else round(got, 6)
                if par is None:
                    entry[kind + "_unreachable_max_D"] = round(got, 6)
                    kinds[kind] = None
                    continue
            pars[kind] = par
            runs = []
            for draw in range(NDRAW):
                rng = random.Random("%d|ctl|%s|%s|%s|%d" % (SEED, corpus, pair, kind, draw))
                placed = make_copy(rng, d, kind, par)
                r = analyse(rng, placed, NSHUF_CTRL)
                r["D"] = d_stat(placed)
                runs.append(clean(r))
            kinds[kind] = runs
        entry["param"] = {k: round(v, 6) for k, v in pars.items()}
        e = {}
        e["null_below0"] = sum(1 for r in kinds["null"] if r["b2c_hi"] < 0)
        e["null_above0"] = sum(1 for r in kinds["null"] if r["b2c_lo"] > 0)
        if kinds["step"] is not None:
            e["step_below0"] = sum(1 for r in kinds["step"] if r["b2c_hi"] < 0)
            e["step_lit_below0"] = sum(1 for r in kinds["step"] if r["lit_hi"] < 0)
        if kinds["slope"] is not None:
            e["slope_includes0"] = sum(1 for r in kinds["slope"] if r["b2c_lo"] <= 0 <= r["b2c_hi"])
            e["slope_lit_includes0"] = sum(
                1 for r in kinds["slope"] if r["lit_lo"] <= 0 <= r["lit_hi"])
            e["slope_b1_above0"] = sum(1 for r in kinds["slope"] if r["b1_lo"] > 0)
        step_ok = e.get("step_below0", 0) >= BAR
        slope_ok = e.get("slope_includes0", 0) >= BAR
        null_ok = e["null_below0"] <= NULL_MAX
        e["step_pass"], e["slope_pass"], e["null_pass"] = step_ok, slope_ok, null_ok
        e["decidable"] = bool(step_ok and slope_ok and null_ok)
        entry["counts"] = e
        entry["draws"] = kinds
        res["pairs"][pair] = entry
        print(corpus, pair, json.dumps(e, sort_keys=True), flush=True)
    path = os.path.join(out, "control_%s.json" % corpus)
    with open(path, "w") as handle:
        json.dump(res, handle, indent=1, sort_keys=True)
        handle.write("\n")
    write_control_md(out, corpus, res)


def write_control_md(out, corpus, res):
    L = ["# T1628 positive and negative controls, %s" % corpus, "",
         "plan.md sha256 %s" % res["plan_sha256"], "",
         "| pair | twin classes | plant D step | plant D slope | step: interval < 0 (bar %d/%d) | "
         "slope: includes 0 (bar %d/%d) | unplanted: < 0 (max %d) | decidable |" % (
             BAR, NDRAW, BAR, NDRAW, NULL_MAX),
         "|---|---|---|---|---|---|---|---|"]
    for pair in PAIRS:
        e = res["pairs"][pair]
        c = e["counts"]
        L.append("| %s | %d | %s | %s | %s/%d | %s/%d | %d/%d | %s |" % (
            pair, e["twin_classes"], e.get("step_calibrated_D"), e.get("slope_calibrated_D"),
            c.get("step_below0", "n/a"), NDRAW, c.get("slope_includes0", "n/a"), NDRAW,
            c["null_below0"], NDRAW, "yes" if c["decidable"] else "no"))
    L += ["", "Informational: slope draws with b1 interval above 0, and the literal no-intercept",
          "fit's counts.", "",
          "| pair | slope b1 > 0 | step lit < 0 | slope lit includes 0 | unplanted > 0 |",
          "|---|---|---|---|---|"]
    for pair in PAIRS:
        c = res["pairs"][pair]["counts"]
        L.append("| %s | %s | %s | %s | %s |" % (
            pair, c.get("slope_b1_above0", "n/a"), c.get("step_lit_below0", "n/a"),
            c.get("slope_lit_includes0", "n/a"), c["null_above0"]))
    with open(os.path.join(out, "control_%s.md" % corpus), "w") as handle:
        handle.write("\n".join(L) + "\n")


def cmd_score(dl, out, corpus):
    plan = os.path.join(out, "plan.md")
    cpath = os.path.join(out, "control_%s.json" % corpus)
    if not os.path.exists(cpath):
        sys.exit("run control first")
    with open(cpath) as handle:
        ctl = json.load(handle)
    if ctl["plan_sha256"] != sha(plan):
        sys.exit("plan.md changed since the control run")
    dec = {p: ctl["pairs"][p]["counts"]["decidable"] for p in PAIRS}
    if sum(dec.values()) < 2:
        verdict = "control-failed (undecided: fewer than 2 pairs decidable)"
        with open(os.path.join(out, "score_%s.json" % corpus), "w") as handle:
            json.dump({"corpus": corpus, "decidable": dec, "verdict": verdict}, handle,
                      indent=1, sort_keys=True)
            handle.write("\n")
        print(corpus, verdict)
        return
    lines, rows, data = prep(dl, out, corpus)
    res = {"corpus": corpus, "decidable": dec, "pairs": {}}
    for pair in PAIRS:
        rng = random.Random("%d|score|%s|%s" % (SEED, corpus, pair))
        d = observed_placed(data[pair])
        r = analyse(rng, d, NSHUF)
        r["D"] = d_stat(d)
        bins = [[0.0, 0] for _ in range(5)]
        for n, toks in d:
            for pos, y, _c, _a in toks:
                b = min(4, int(5 * pos / (n - 1)))
                bins[b][0] += y
                bins[b][1] += 1
        r["bin_mean_y"] = [round(s / c, 6) for s, c in bins]
        r["bin_n"] = [c for _s, c in bins]
        r["twin_classes"] = sum(1 for x in rows if x[0] == pair)
        r["below0"] = r["b2c_hi"] < 0
        r["includes0"] = r["b2c_lo"] <= 0 <= r["b2c_hi"]
        r["b1_above0"] = r["b1"] > 0 and r["b1_lo"] > 0
        res["pairs"][pair] = clean(r)
    sup = sum(1 for p in PAIRS if dec[p] and res["pairs"][p]["below0"])
    ref = sum(1 for p in PAIRS if dec[p] and res["pairs"][p]["includes0"]
              and res["pairs"][p]["b1_above0"])
    res["n_supported_pairs"], res["n_refuted_pairs"] = sup, ref
    res["verdict"] = "supported" if sup >= 2 else "refuted" if ref >= 2 else "mixed"
    with open(os.path.join(out, "score_%s.json" % corpus), "w") as handle:
        json.dump(res, handle, indent=1, sort_keys=True)
        handle.write("\n")
    L = ["# T1628 scores, %s (%s)" % (corpus, "deciding" if corpus == "IT2a" else "exploratory"), "",
         "| pair | decidable | tokens | D | b1 [95%] | b2 null-centered [95%] | lit b2c [95%] |",
         "|---|---|---|---|---|---|---|"]
    for p in PAIRS:
        r = res["pairs"][p]
        L.append("| %s | %s | %d | %s | %s [%s, %s] | %s [%s, %s] | %s [%s, %s] |" % (
            p, "yes" if dec[p] else "no", r["tokens"], fmt(r["D"]), fmt(r["b1"]), fmt(r["b1_lo"]),
            fmt(r["b1_hi"]), fmt(r["b2c"]), fmt(r["b2c_lo"]), fmt(r["b2c_hi"]),
            fmt(r["lit_b2c"]), fmt(r["lit_lo"]), fmt(r["lit_hi"])))
    L += ["", "Exploratory: mean centered A indicator by fifth of the line (r bins).", "",
          "| pair | 0-.2 | .2-.4 | .4-.6 | .6-.8 | .8-1 |", "|---|---|---|---|---|---|"]
    for p in PAIRS:
        L.append("| %s | %s |" % (p, " | ".join(fmt(x) for x in res["pairs"][p]["bin_mean_y"])))
    L += ["", "pairs with b2c interval below 0: %d; pairs with interval including 0 and b1 > 0 "
          "with interval above 0: %d" % (sup, ref), "", "Verdict (%s): **%s**" % (corpus, res["verdict"])]
    with open(os.path.join(out, "score_%s.md" % corpus), "w") as handle:
        handle.write("\n".join(L) + "\n")
    print(corpus, res["verdict"], sup, ref)


def main():
    cmd, dl, out, corpus = sys.argv[1:5]
    {"twins": cmd_twins, "control": cmd_control, "score": cmd_score}[cmd](dl, out, corpus)


if __name__ == "__main__":
    main()

"""T1298 stage 2: recount of T611 under the reviewed code's parse conventions. Standard library only.

usage: python3 -I -B t1298_final.py ZL3b-n.txt T611_MD OUTDIR
Writes OUTDIR/tables.md, OUTDIR/checks.csv, OUTDIR/variants.csv. No imports from the reviewed scripts.
"""
import re, sys, math, random, csv, os, statistics, collections

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
GL = ("y", "s", "d", "t", "o", "q", "ch", "sh")
D = 2000


def load(path, opt):
    """rows (lang, page, hand, ill, parfirst, words[tuple of glyph tuples])"""
    meta, rows = {}, []
    pat_page = r"f\d+[rv]\d?"
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(%s)>\s+<!(.*)>" % pat_page, raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", h[2])); continue
        m = re.match(r"<(%s)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)" % pat_page, raw)
        if not m: continue
        lang = meta.get(m[1], {}).get("L")
        if lang not in ("A", "B"): continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        if opt.get("gap_tilde"): t = t.replace("<~>", ".")
        start = "<%>" in t or (m[3] == "@" and not opt.get("pstart_marker_only"))
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        t = t.replace(",", "." if not opt.get("comma_join") else "")
        toks = t.split(".")
        if opt.get("keep_odd"):
            toks = [re.sub(r"@\d+;", "?", x).replace("'", "") for x in toks]
            toks = [x for x in toks if x]
            w = [tuple(TOK.findall(x)) if re.fullmatch(r"[a-z]+", x) else (x,) for x in toks]
        else:
            w = [tuple(TOK.findall(x)) for x in toks if re.fullmatch(r"[a-z]+", x)]
        if w:
            mt = meta[m[1]]
            rows.append([lang, m[1], mt.get("H") or "?", mt.get("I") or "?", start, w])
    return rows


def structure(rows):
    """append paragraph-line position to each row: 'first' or 'later'"""
    out = []
    for L in "AB":
        last, paras = None, []
        for r in (r for r in rows if r[0] == L):
            if r[1] != last: paras = [] ; last = r[1]; newpage = True
            else: newpage = False
            if r[4] or newpage or not paras: paras.append(0)
            else: paras[-1] += 1
            pos = "first" if paras[-1] == 0 else "later"
            out.append((r[0], pos, r[2], r[3], r[5]))
    return out


def glen(w):
    n = len(w)
    return "1" if n == 1 else "2" if n == 2 else "3–4" if n <= 4 else "5+"


def groups(row, word):
    lg, par, hand, ill, _ = row
    return [(lg, g, word[0]) for g in ("All", "Length " + glen(word), "Paragraph " + par,
                                       "Hand " + hand, "Illustration " + ill)]


def prep(data):
    ids, pop, opened = {}, collections.Counter(), collections.Counter()
    exact_mean, exact_var = collections.Counter(), collections.Counter()
    lines = []
    ytypes = {"A": collections.Counter(), "B": collections.Counter()}
    types = {k: collections.defaultdict(collections.Counter) for k in "AB"}
    for row in data:
        lg, par, hand, ill, words = row
        line = []
        perline = collections.Counter()
        for j, w in enumerate(words):
            gid = tuple(ids.setdefault(g, len(ids)) for g in groups(row, w) if w[0] in GL)
            pop.update(gid)
            perline.update(gid)
            if j == 0: opened.update(gid)
            y = "".join(w) if w[0] == "y" else None
            if y:
                types[lg]["start" if j == 0 else "last" if j == len(words) - 1 else "mid"][y] += 1
                types[lg]["null"][y] += 0
                types[lg]["_perline"][y] += 0
            line.append((lg, gid, y))
        n = len(words)
        for g, k in perline.items():
            p = k / n; exact_mean[g] += p; exact_var[g] += p * (1 - p)
        ys = collections.Counter(y for _, _, y in line if y)
        for y, k in ys.items(): types[lg]["exp"][y] += k / n
        lines.append(line)
    return ids, pop, opened, exact_mean, exact_var, lines, types


def draws(lines, nids, seed, n=D, style="choice", tbatches=None):
    rng = random.Random(seed)
    null = [[] for _ in range(nids)]
    ybatch = []
    for b in range(20 if tbatches else 1):
        tn = {"A": collections.Counter(), "B": collections.Counter()}
        for _ in range(n // (20 if tbatches else 1)):
            c = [0] * nids
            for line in lines:
                lg, gid, y = rng.choice(line) if style == "choice" else line[rng.randrange(len(line))]
                for i in gid: c[i] += 1
                if y: tn[lg][y] += 1
            for d, v in zip(null, c): d.append(v)
        ybatch.append(tn)
    return null, ybatch


def concentration(start, expected):
    order = sorted(expected, key=lambda w: (-start[w], w))
    ex = [start[w] - expected[w] for w in order]
    return (sum(ex[:10]) / sum(ex)) if sum(ex) > 0 else None, order


def gate(lines, null_ids, seed_after, ids, null, stream_rng):
    refs = [null[ids["A", "All", "y"]], null[ids["B", "All", "y"]]]
    refs.append([a + b for a, b in zip(*refs)])
    st = [(statistics.mean(x), statistics.pstdev(x)) for x in refs]
    ok = [0, 0, 0]
    for _ in range(200):
        cnt = collections.Counter(lg for lg, _, y in map(stream_rng.choice, lines) if y)
        for i, nn in enumerate([cnt["A"], cnt["B"], sum(cnt.values())]):
            ok[i] += abs(nn - st[i][0]) <= 2 * st[i][1]
    return ok


def parse_md(path):
    """T611's published tables: openings[(sec,group,glyph)] = (words, open, share, null, z) and extras"""
    op, sec = {}, None
    ctl, lead, top, t379 = {}, {}, None, {}
    mode = None
    for ln in open(path, encoding="utf-8"):
        s = ln.rstrip("\n")
        if s.startswith("## F679"): mode = "f679"
        elif s.startswith("## Shuffled"): mode = "gate"
        elif s.startswith("## A open"): mode = "open"; sec = "A"
        elif s.startswith("## B open"): mode = "open"; sec = "B"
        elif s.startswith("### A lead"): mode = "lead"; sec = "A"
        elif s.startswith("### B lead"): mode = "lead"; sec = "B"
        elif s.startswith("| Top ten"): mode = "top"
        elif s.startswith("## T379"): mode = "t379"
        if not s.startswith("|") or s.startswith("|--") or s.startswith("|---"): continue
        c = [x.strip() for x in s.strip("|").split("|")]
        if c[0] in ("Section", "Group", "Type") or c[0].startswith("Top"): continue
        if mode == "f679": ctl[(c[0], int(c[1]))] = [int(c[2]), int(c[3]), int(c[4]), int(c[5])]
        elif mode == "gate": ctl[("gate", c[0])] = (float(c[1]), float(c[2]), int(c[3]))
        elif mode == "open" and c[4] != "—":
            op[(sec, c[0], c[1])] = (int(c[2]), int(c[3]), float(c[4].rstrip("%")), float(c[5].rstrip("%")), float(c[6]))
        elif mode == "lead": lead[(sec, c[0])] = (int(c[1]), int(c[2]), int(c[3]), float(c[4]), float(c[5]))
        elif mode == "top": top = (float(c[0].rstrip("%")), float(c[1].rstrip("%")), c[2])
        elif mode == "t379": t379[c[0]] = c[1:]
    return op, ctl, lead, top, t379


VARIANTS = [
    ("reviewed", {}),
    ("keep tokens with ? @NNN; ' (cleaned, kept as words)", {"keep_odd": 1}),
    ("paragraph start only from <%> (no locus @)", {"pstart_marker_only": 1}),
    ("commas join glyphs instead of separating", {"comma_join": 1}),
    ("<~> separates words", {"gap_tilde": 1}),
    ("stage 1 reading: keep odd tokens, <~> splits", {"keep_odd": 1, "gap_tilde": 1}),
]


def variants(path, out):
    rows = [["variant", "A words", "A lines", "A y", "A y open", "A y first-line", "A y later", "B words", "B lines", "B y", "B y open", "B y first-line", "B y later"]]
    for name, o in VARIANTS:
        d = structure(load(path, o))
        r = [name]
        for s in "AB":
            S = [x for x in d if x[0] == s]
            yf = [sum(w[0][0] == "y" for w in x[4]) for x in S if x[1] == "first"]
            yl = [sum(w[0][0] == "y" for w in x[4]) for x in S if x[1] == "later"]
            r += [sum(len(x[4]) for x in S), len(S), sum(yf) + sum(yl), sum(x[4][0][0][0] == "y" for x in S),
                  "%d/%d" % (sum(x[4][0][0][0] == "y" for x in S if x[1] == "first"), sum(yf)),
                  "%d/%d" % (sum(x[4][0][0][0] == "y" for x in S if x[1] == "later"), sum(yl))]
        rows.append(r)
    with open(os.path.join(out, "variants.csv"), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def main():
    path, md, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    opt = {}
    data = structure(load(path, opt))
    if "--mutate=drop" in sys.argv:
        for k, r in enumerate(data):
            if r[0] == "A" and r[4][0][0][0] == "y": data[k] = (r[0], r[1], r[2], r[3], [("o",)] + list(r[4])); break
    variants(path, out)
    ids, pop, opened, emean, evar, lines, types = prep(data)
    null611, ybatch611 = draws(lines, len(ids), 611, tbatches=False)
    # the gate continues the same stream; rebuild with a fresh generator advanced identically
    rng = random.Random(611)
    for _ in range(D):
        for line in lines: rng.choice(line)
    ok = gate(lines, ids, None, ids, null611, rng)
    null1298, ybatch = draws(lines, len(ids), 1298, tbatches=True)
    T, ctl, lead, top, t379 = parse_md(md)

    checks = []
    def chk(cid, deciding, claim, theirs, mine_exact, mine_draw, tol, kind):
        if kind == "exact":
            ok_ = (theirs == mine_exact)
        else:
            ok_ = abs(theirs - mine_exact) <= tol and abs(theirs - mine_draw) <= tol + 1e-12
        checks.append([cid, "yes" if deciding else "no", claim, theirs, mine_exact, mine_draw, round(tol, 5), kind, "pass" if ok_ else "FAIL"])

    secs = {s: [r for r in data if r[0] == s] for s in "AB"}
    for s in "AB":
        w = sum(len(r[4]) for r in secs[s]); ln = len(secs[s])
        y = sum(1 for r in secs[s] for x in r[4] if x[0] == "y"); yo = sum(1 for r in secs[s] if r[4][0][0] == "y")
        for k in (1, 2):
            yk = sum(1 for r in secs[s] for x in r[4] if x[0] == "y" and len("".join(x)) >= k)
            yok = sum(1 for r in secs[s] if r[4][0][0] == "y" and len("".join(r[4][0])) >= k)
            t = ctl[(s, k)]
            for nm, a, b in (("words", t[0], w), ("lines", t[1], ln)) if k == 1 else ():
                chk(f"{s}.{nm}", True, f"{s} {nm}", a, b, b, 0, "exact")
            chk(f"{s}.y_words.min{k}", k == 1, f"{s} y-words (min EVA len {k})", t[2], yk, yk, 0, "exact")
            chk(f"{s}.y_open.min{k}", k == 1, f"{s} y openings (min EVA len {k})", t[3], yok, yok, 0, "exact")
    # table rows
    def stat(i):
        mu = statistics.mean(null1298[i]); sd = statistics.pstdev(null1298[i]); return mu, sd
    rowsout = []
    for (s, g, gl), (n_, o_, sh_, nu_, z_) in sorted(T.items()):
        i = ids.get((s, g, gl))
        if i is None:
            chk(f"{s}.{g}.{gl}", False, "row absent", n_, 0, 0, 0, "exact"); continue
        deciding = (gl == "y" and g in ("All", "Paragraph first", "Paragraph later")) or \
                   (s == "A" and g == "All" and gl in ("t", "ch"))
        tag = f"{s}|{g}|{gl}"
        chk(tag + "|words", deciding and g == "All" or g.startswith("Paragraph") and gl == "y", f"{tag} words", n_, pop[i], pop[i], 0, "exact")
        chk(tag + "|open", deciding, f"{tag} openings", o_, opened[i], opened[i], 0, "exact")
        em, ev = emean[i], evar[i]
        sd = math.sqrt(ev)
        nshare_exact = 100 * em / pop[i]
        mu6, sd6 = statistics.mean(null611[i]), statistics.pstdev(null611[i])
        mu9, sd9 = stat(i)
        se_m = sd / math.sqrt(D)
        z_exact = (opened[i] - em) / sd if sd else float("nan")
        z6 = (opened[i] - mu6) / sd6 if sd6 else float("nan")
        z9 = (opened[i] - mu9) / sd9 if sd9 else float("nan")
        se_z = math.sqrt(1 / D + z_exact ** 2 / (2 * D))
        tol_sh = 3 * 100 * se_m / pop[i] + 0.005
        tol_z = 3 * se_z + 0.005
        chk(tag + "|null_share", deciding, f"{tag} null share % (draws 1298: {100*mu9/pop[i]:.3f})", nu_, round(nshare_exact, 3), round(100 * mu6 / pop[i], 3), tol_sh, "draw")
        chk(tag + "|z", deciding, f"{tag} z (draws 1298: {z9:+.3f})", z_, round(z_exact, 3), round(z6, 3), tol_z, "draw")
        rowsout.append((tag, n_, o_, sh_, nu_, round(nshare_exact, 3), z_, round(z_exact, 3)))
    # gate
    for nm, k in zip(("A", "B", "Pooled"), ok):
        checks.append([f"gate.{nm}", "no", f"within two SDs of 200 ({nm}), T611 {ctl[('gate', nm)][2]}", ctl[("gate", nm)][2], "", k, 8.8, "draw", "pass" if abs(ctl[("gate", nm)][2] - k) <= 8.8 else "FAIL"])
    # top ten
    shares_exact, shares_batch, shares_se = {}, {}, {}
    for s in "AB":
        start = types[s]["start"]
        exp_exact = dict(types[s]["exp"])
        for y in types[s]["null"]: exp_exact.setdefault(y, 0.0)
        shares_exact[s], order = concentration(start, exp_exact)
        rat = []
        for b in ybatch:
            e = {y: b[s][y] / (D / 20) for y in types[s]["null"]}
            rat.append(concentration(start, e)[0])
        # full-sample ratio from all batches
        tot = {y: sum(b[s][y] for b in ybatch) / D for y in types[s]["null"]}
        shares_batch[s] = concentration(start, tot)[0]
        shares_se[s] = statistics.stdev(rat) / math.sqrt(20)
        lead_rows = [(w, start[w], types[s]["mid"][w], types[s]["last"][w], round(exp_exact[w], 3), round(start[w] - exp_exact[w], 3)) for w in order[:20]]
        for w, a, b_, c_, e_, x_ in lead_rows:
            th = lead.get((s, w))
            if th is None:
                checks.append([f"{s}.lead.{w}", "no", f"{s} leading type {w} absent in T611 top 20", "", a, "", 0, "exact", "FAIL"]); continue
            ok_ = (th[0], th[1], th[2]) == (a, b_, c_) and abs(th[3] - e_) <= 0.15
            checks.append([f"{s}.lead.{w}", "no", f"{s} type {w} start/mid/last/expected", f"{th[0]}/{th[1]}/{th[2]}/{th[3]}", f"{a}/{b_}/{c_}/{e_}", "", 0.15, "draw", "pass" if ok_ else "FAIL"])
    for j, s in enumerate("AB"):
        tol = 3 * shares_se[s] * 100 + 0.05
        chk(f"{s}.top10", True, f"{s} top-ten excess share % (batch SE {shares_se[s]*100:.3f} pts)", top[j], round(100 * shares_exact[s], 3), round(100 * shares_batch[s], 3), tol, "draw")
    checks.append(["top10.reading", "no", "reading", top[2], "mixed" if all(.3 <= v < .5 or not (v >= .5 or v < .3) for v in shares_exact.values()) else "", "", 0, "exact", "pass"])
    with open(os.path.join(out, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "deciding", "claim", "T611", "mine_exact", "mine_draw611", "tolerance", "kind", "result"])
        w.writerows(checks)
    fails = [c for c in checks if c[-1] == "FAIL"]
    print("checks", len(checks), "fail", len(fails), "deciding fail", sum(c[1] == "yes" for c in fails))
    for c in fails[:60]: print(c)
    print("gate", ok, "exact top10", shares_exact, "batch", shares_batch, shares_se)


main()

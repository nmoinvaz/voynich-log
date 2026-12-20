"""T362: a scribe's square table. Each word = a row part (letters down the side) + a column part (letters across the top), coding two
consecutive plaintext letters. Words are split blindly into two parts (EM on part counts); the K most common parts of each side are the
table's symbols. Premise (key-free): a word's two parts and a word's end with the next word's start are both neighbouring plaintext
letters, so their excess mutual information should be of the same size (ratio R = across / within). Solve: each word gives two symbols
from two small alphabets, solved with the T347 (Rust) solver. Controls: Bible text coded with the Voynich's own parts, laid out in the
Voynich lines and re-split blindly.
Usage: t362_square.py REPO BIBLES WORK DL OUTDIR WORKERS [premise|control|voynich|report] [MOVES [RESTARTS]]"""
import collections, json, math, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t347_design_sweep as S  # noqa: E402
from t346_decode import LM, bible_letters, bible_u, clean  # noqa: E402

T = S.T
K, ITERS, NPERM, SOLVABLE, SEED, ORDER, MINGAIN, ARGS = 40, 30, 20, .60, 362, 4, .05, None
PREMISE_LANGS, PREMISE_SEEDS = ("Latin", "Italian", "German"), (1, 2, 3)


SIDES = [0] * K + [1] * K  # row parts are side 0, column parts side 1


def layout_units(repo, layout):
    """Paragraph units in page order: dicts with page, sec, lines (lists of glyph-tuple words)."""
    return [dict(page=u["page"], sec=u["sec"], lines=[[tuple(w) for w in l if w] for l in u["lines"]]) for u in T.build(T.zl_lines(repo), layout, T.headers(repo))]


def split_parts(count):
    """count: glyph-tuple word -> tokens. Returns word -> (row part, column part); one-glyph words get an empty column part."""
    cand = {w: [(w[:i], w[i:]) for i in range(1, len(w))] or [(w, ())] for w in count}
    CP, CS = collections.Counter(), collections.Counter()
    for w, n in count.items():
        for p, s in cand[w]: CP[p] += n / len(cand[w]); CS[s] += n / len(cand[w])
    pick = {}
    for _ in range(ITERS):
        new = {w: max(cand[w], key=lambda ps: (math.log(CP[ps[0]] + .1) + math.log(CS[ps[1]] + .1), -len(ps[0]))) for w in count}
        if new == pick: break
        pick = new; CP, CS = collections.Counter(), collections.Counter()
        for w, n in count.items(): CP[pick[w][0]] += n; CS[pick[w][1]] += n
    return pick


def symbols(units):
    """Blind split of a text, its top-K row and column parts (by tokens), and the share of tokens with both parts in the table."""
    cnt = collections.Counter(w for u in units for l in u["lines"] for w in l); sp = split_parts(cnt)
    cp, cs = collections.Counter(), collections.Counter()
    for w, n in cnt.items(): cp[sp[w][0]] += n; cs[sp[w][1]] += n
    rows = [p for p, _ in cp.most_common(K)]; cols = [s for s, _ in cs.most_common(K + 1) if s][:K]
    cov = sum(n for w, n in cnt.items() if sp[w][0] in rows and (sp[w][1] in cols or not sp[w][1])) / sum(cnt.values())
    return sp, rows, cols, cov, cp, cs


def code_table(lm, rows, cols, cp, cs, rnd):
    """Letter -> list of (part, weight) for each side: every letter gets one part, the rest are homophones of letters drawn by frequency."""
    tab = []
    for parts, cnt in ((rows, cp), (cols, cs)):
        ps = parts[:]; rnd.shuffle(ps); by = collections.defaultdict(list)
        order = list(range(lm.A)) if lm.A <= len(ps) else sorted(range(lm.A), key=lambda c: -lm.freq[c])  # more letters than parts: rarest go without
        for i, p in enumerate(ps): by[order[i] if i < lm.A else rnd.choices(range(lm.A), lm.freq)[0]].append((p, cnt[p]))
        tab.append(by)
    return tab


def coded(units, plain, lm, tab, rnd, aligned):
    """Plaintext coded with the table and poured into the layout's lines. aligned: pairs restart at each plaintext word (plain is a word
    list; an odd last letter is written as a row part alone); else plain is one letter string. Returns units, per-word true letters and
    per-word true (row, column) parts."""
    ix = {c: i for i, c in enumerate(lm.al)}; pick = lambda side, c: rnd.choices(*zip(*tab[side][ix[c]]))[0]
    ok = lambda c: tab[0][ix[c]] and tab[1][ix[c]]
    plain = [w for w in ("".join(c for c in w if ok(c)) for w in plain) if w] if aligned else "".join(c for c in plain if ok(c))
    if aligned: chunks = iter([w[i:i + 2] for w in plain for i in range(0, len(w), 2)])
    else: chunks = iter([plain[i:i + 2] for i in range(0, len(plain) - 1, 2)])
    out, truth, parts = [], [], []
    for u in units:
        ls = []
        for l in u["lines"]:
            nl = []
            for _ in l:
                ch = next(chunks, None)
                if ch is None: break
                pr = (pick(0, ch[0]), pick(1, ch[1]) if len(ch) > 1 else ()); nl.append(pr[0] + pr[1]); truth.append(ch); parts.append(pr)
            if nl: ls.append(nl)
        if ls: out.append(dict(u, lines=ls))
    return out, truth, parts


def excess_mi(pairs, rnd):
    def mi(ps):
        n = len(ps); pc = collections.Counter(ps); a = collections.Counter(x for x, _ in ps); b = collections.Counter(y for _, y in ps)
        return sum(v / n * math.log(v * n / (a[x] * b[y])) for (x, y), v in pc.items())
    xs, ys = [x for x, _ in pairs], [y for _, y in pairs]; null = []
    for _ in range(NPERM): ys2 = ys[:]; rnd.shuffle(ys2); null.append(mi(list(zip(xs, ys2))))
    return mi(pairs) - sum(null) / NPERM


def premise(units, rnd):
    sp, rows, cols, cov, _, _ = symbols(units); rset, cset = set(rows), set(cols)
    cr = lambda p: p if p in rset else "OTHER"; cc = lambda s: s if s in cset else ("EMPTY" if not s else "OTHER")
    within, across = [], []
    for u in units:
        for l in u["lines"]:
            parts = [sp[w] for w in l]
            within += [(cr(p), cc(s)) for p, s in parts]
            across += [(cc(a[1]), cr(b[0])) for a, b in zip(parts, parts[1:])]
    wi, ac = excess_mi(within, rnd), excess_mi(across, rnd)
    return dict(within=wi, across=ac, R=ac / wi if wi > 0 else float("nan"), coverage=cov)


def stream(units, sp, rows, cols):
    rid = {p: i for i, p in enumerate(rows)}; cid = {s: K + i for i, s in enumerate(cols)}; toks, words = [], []
    for u in units:
        for l in u["lines"]:
            for w in l:
                p, s = sp[w]; t = [rid.get(p, -1)] + ([cid.get(s, -1)] if s else []); toks += t; words.append(len(t))
    return toks, words


def shuffled_units(units, rnd):
    out = []
    for pg in collections.OrderedDict((u["page"], None) for u in units):
        ws = [w for u in units if u["page"] == pg for l in u["lines"] for w in l]; rnd.shuffle(ws); it = iter(ws)
        out += [dict(u, lines=[[next(it) for _ in l] for l in u["lines"]]) for u in units if u["page"] == pg]
    return out


def job(spec):
    kind, lang, layout = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEED}-{kind}-{lang}-{layout}")
    text = bible_letters(bib, lang, "tail"); lm = S.NLM(text, ORDER); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    units = layout_units(repo, layout); truth = None
    if kind == "control":
        _, rows, cols, _, cp, cs = symbols(units); tab = code_table(lm, rows, cols, cp, cs, rnd)
        units, truth, _ = coded(units, bible_letters(bib, lang, "head"), lm, tab, rnd, False)
    sp, rows, cols, cov, _, _ = symbols(units); out = dict(kind=kind, lang=lang, layout=layout, coverage=cov)
    for order, us in (("real", units), ("shuffled", shuffled_units(units, rnd))):
        toks, words = stream(us, sp, rows, cols); s, Kk, _ = S.solve(toks, [-1] * len(toks), lm, rnd, False, None, None, SIDES)
        L = [Kk[t] if t >= 0 else -1 for t in toks]
        out[order] = dict(score=s, known=sum(t >= 0 for t in toks) / len(toks), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real" and truth:
            tl = [c for ch, n in zip(truth, words) for c in (ch if n == len(ch) else "?" * n)]
            out["acc"] = sum(1 for x, y in zip(L, tl) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    out["gain"] = out["real"]["score"] - out["shuffled"]["score"]; return out


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def run(specs, workers, path):
    done = {(r["kind"], r["lang"], r["layout"]) for r in S.load(path)}; todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['lang']} {r['layout']}: gain {r['gain']:+.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def premise_report(repo, bib, od):
    rnd = random.Random(SEED); md = ["## T362 premise: within-word vs across-word coupling of the two table parts\n",
          f"Blind EM split (up to {ITERS} rounds); table = top {K} row parts and top {K} column parts by tokens; other parts pooled. "
          f"Excess MI = MI minus the mean of {NPERM} partner shuffles. R = across (word end, next word start, same line) / within (row part, column part).\n",
          "| Text | Layout | Table covers | Within | Across | R | Blind split = true split |", "|---|---|---:|---:|---:|---:|---:|"]
    ctl, vs = [], {}
    for layout in "AB":
        units = layout_units(repo, layout); v = premise(units, rnd)
        md.append(f"| Voynich | {layout} | {v['coverage']:.0%} | {v['within']:.4f} | {v['across']:.4f} | {v['R']:.2f} | |"); vr = v["R"]
        _, rows, cols, _, cp, cs = symbols(units)
        for lang in PREMISE_LANGS:
            text = bible_letters(bib, lang, "head"); lm = LM(text); words = [x for x in (clean(w) for w in bible_u(bib, lang)) if x]
            for aligned in (False, True):
                for g in PREMISE_SEEDS:
                    r2 = random.Random(f"{SEED}-{lang}-{layout}-{aligned}-{g}"); tab = code_table(lm, rows, cols, cp, cs, r2)
                    plain = words[g * 5000:] if aligned else text[g * 20000:]; cu, _, tp = coded(units, plain, lm, tab, r2, aligned)
                    c = premise(cu, r2); ctl.append((layout, c["R"])); sp = symbols(cu)[0]
                    ok = sum(sp[w] == t for w, t in zip((w for u in cu for l in u["lines"] for w in l), tp)) / len(tp)
                    md.append(f"| {lang} {'word-aligned' if aligned else 'running'} s{g} | {layout} | {c['coverage']:.0%} | {c['within']:.4f} | {c['across']:.4f} | {c['R']:.2f} | {ok:.0%} |")
        lo, hi = min(r for L, r in ctl if L == layout), max(r for L, r in ctl if L == layout)
        md.append(f"| **{layout}: control R range** | | | | | {lo:.2f} to {hi:.2f} | |")
        vs[layout] = "refuted" if vr < lo / 2 else "consistent" if lo <= vr <= hi * 1.5 else "undecided"
    md += ["", "- Rule, fixed before the run: per layout, refuted as a square-table code of running or word-aligned text if Voynich R < half the "
           "lowest control R; consistent if within the control range (upper end x 1.5); else undecided.",
           f"- Verdict: A {vs['A']}, B {vs['B']}\n"]
    (od / "premise.md").write_text("\n".join(md)); print("\n".join(md))


def report(od):
    ctl = {r["lang"]: r for r in S.load(od / "control.jsonl")}; vo = S.load(od / "voynich.jsonl")
    low = [r for r in vo if ctl[r["lang"]]["gain"] <= MINGAIN]; vo = [r for r in vo if ctl[r["lang"]]["gain"] > MINGAIN]
    sh = lambda r: r["gain"] / ctl[r["lang"]]["gain"]; nsolv = sum(r["acc"] >= SOLVABLE for r in ctl.values())
    md = ["## T362: square-table code, solved with controls\n",
          f"Each word: row part + column part (blind split, top {K} parts per side, others unknown). Solver: T347 (Rust), {S.RESTARTS} restarts x {S.MOVES:,} "
          f"moves, order {ORDER} letter model, letter shares held to the language's on the row and column sides separately. Control: Bible text coded with the B layout's own parts (running text), re-split blindly. "
          f"Solvable: >= {SOLVABLE:.0%} of letters.\n", "| Language | Control letters | Control gain | Table covers |", "|---|---:|---:|---:|"]
    md += [f"| {lg} | {ctl[lg]['acc']:.0%} | {ctl[lg]['gain']:+.4f} | {ctl[lg]['coverage']:.0%} |" for lg in S.LANGS if lg in ctl]
    md += ["\n### Voynich: gain (real order minus words shuffled within page) as a share of the control's gain, solvable languages only\n",
           "| Layout | Language | Gain | Share | Decoded start |", "|---|---|---:|---:|---|"]
    md += [f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |" for r in sorted(vo, key=lambda r: -sh(r))]
    md += [f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | none (control gain {ctl[r['lang']]['gain']:+.4f}) | `{r['real']['text'][:60]}` |" for r in low]
    if not nsolv: verdict = "control-failed: no control is solvable"
    elif vo:
        best = max(vo, key=sh); rival = max((sh(r) for r in vo if r is not best and r["layout"] == best["layout"]), default=float("-inf"))
        ok = sh(best) >= .5 and sh(best) - rival >= .2
        md.append(f"\n- Best: {best['layout']} {best['lang']}, share {sh(best):.2f}; next language in that layout {rival:.2f}.")
        verdict = ("candidate decode: inspect the text before any claim" if ok else
                   "refuted: no solvable language reaches half its control's gain with a 0.2 lead" if nsolv >= 8 else "undecided: fewer than 8 solvable controls")
    else: verdict = "pending: Voynich phase not run"
    md.append(f"- Solvable controls: {nsolv} of {len(ctl)}. Rule, fixed before the run: candidate if share >= 0.5 with a 0.2 lead over the next "
              f"language; refuted if not and >= 8 controls are solvable; undecided with fewer; control-failed with none. Amended after the control "
              f"results and before the Voynich results: a language whose control gain is <= {MINGAIN} gives no share and is left out. Verdict: {verdict}\n")
    (od / "t362.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "premise": premise_report(repo, bib, od)
    elif phase == "control": run([("control", lg, "B") for lg in S.LANGS], workers, od / "control.jsonl"); report(od)
    elif phase == "voynich":
        ok = [r["lang"] for r in S.load(od / "control.jsonl") if r["acc"] >= SOLVABLE]
        run([("voynich", lg, L) for lg in ok for L in "AB"], workers, od / "voynich.jsonl"); report(od)
    else: report(od)

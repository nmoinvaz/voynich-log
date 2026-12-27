"""T473: variant and shared signs in the key, on T423's word-halves pipeline at T538's settings (see results/t473/plan.md).
Part 1 merges free-variant glyph pairs (k/t, l/r, ch/sh, a/o singly and all four) before the blind mdl segmenter. Part 2 lets up to 4
units take two letters, the letter chosen per occurrence by the letter model in context (solver_t473, VOYNICH_ANNEAL_T473). The 4 units
are chosen blind from a single-valued solve of the same text (select_units). Each part is gated by a positive control on Naibbe.
Usage: t473_run.py REPO BIBLES WORK DL OUTDIR WORKERS PHASE MOVES RESTARTS
PHASE: gate1 | gate2 | control1:CFG | voynich1:CFG | timm1:CFG | control2 | voynich2 | timm2 | report"""
import collections, json, os, random, re, statistics, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402

S, bible_letters = H.S, H.bible_letters
CFGS = {"all4": {"t": "k", "r": "l", "sh": "ch", "o": "a"}, "kt": {"t": "k"}, "lr": {"r": "l"}, "chsh": {"sh": "ch"}, "ao": {"o": "a"}}
GATE_N = {"all4": 4, "kt": 1, "lr": 1, "chsh": 1, "ao": 1}
NSEED, BAR, SOLVABLE, NMIN, WANT, BITRATE, K2RATE = 3, .60, .60, 50, 4, .20, .01
SEEDTAG = "473"
RUST2 = os.environ.get("VOYNICH_ANNEAL_T473")


def merge_pages(pages, mp):
    return [[tuple(mp.get(g, g) for g in w) for w in pg] for pg in pages] if mp else pages


def solve2(toks, lm, rnd, tw=None):
    """The T347 Rust solve with prev all -1 and single-id groups; tw = [(unit, second letter)] turns the two-value mode on.
    Returns per-trigram score, key K, and (k2, bit strings) with tw."""
    A, nt, order = lm.A, max(toks) + 1, getattr(lm, "order", 3)
    head = f"solve {A} {S.LAMBDA!r} {S.MOVES} {S.RESTARTS} {rnd.getrandbits(63)} 0 {S.T0!r} {S.T1!r} {S.SRATE!r} {order} {S.lpfile(lm)} {len(toks)}"
    parts = [head, " ".join(map(repr, lm.freq)), " ".join(map(str, toks)), " ".join(["-1"] * len(toks)), str(nt),
             " ".join(f"1 {v}" for v in range(nt)), " ".join(map(repr, lm.pf)), repr(S.GRATE), "0"]
    if tw: parts.append(f"twovalue {len(tw)} {BITRATE!r} {K2RATE!r} " + " ".join(f"{u} {c}" for u, c in tw))
    out = subprocess.run([RUST2], input=" ".join(parts), capture_output=True, text=True, check=True).stdout.split("\n")
    K = [int(x) for x in out[1].split()]
    return float(out[0]), K, ([int(x) for x in out[3].split()], out[4].split()) if tw else None


def select_units(seq, K0, lm):
    """Blind choice of up to WANT units for a second letter, from the baseline key K0 and the letter model only (plan.md)."""
    A, order, lp, n = lm.A, lm.order, lm.lp, len(seq)
    L = [K0[t] if t >= 0 else -1 for t in seq]; ok = [False] * n; ix = [0] * n; run = 0
    for j in range(n):
        run = run + 1 if L[j] >= 0 else 0
        if run >= order:
            ok[j] = True
            for m in range(j - order + 1, j + 1): ix[j] = ix[j] * A + L[m]
    pw = [A ** d for d in range(order)]; pos = collections.defaultdict(list)
    for i, t in enumerate(seq):
        if t >= 0: pos[t].append(i)
    best = []
    for u, ps in pos.items():
        if len(ps) < NMIN: continue
        k = K0[u]; gain = [0.0] * A; wins = [0] * A
        for i in ps:
            ws = [(ix[j], pw[j - i]) for j in range(i, min(i + order, n)) if ok[j]]
            if not ws: continue
            w0 = sum(lp[x] for x, _ in ws)
            for c in range(A):
                if c == k: continue
                dl = sum(lp[x + (c - k) * w] for x, w in ws) - w0
                if dl > 0: gain[c] += dl; wins[c] += 1
        c = [(gain[c] / len(ps), -c) for c in range(A) if c != k and .2 <= wins[c] / len(ps) <= .8 and gain[c] > 0]
        if c: best.append((-max(c)[0], u, -max(c)[1]))
    best.sort()
    return [(u, c) for _, u, c in best[:WANT]]


def read(seq, K, lm, two=None, tw=None):
    """Letter per token (-1 unknown); with the two-value output, an active unit's occurrence takes its bit's letter."""
    L = [K[t] if t >= 0 else -1 for t in seq]
    if two:
        for (u, _), c2, bits in zip(tw, two[0], two[1]):
            for i, b in zip([i for i, t in enumerate(seq) if t == u], bits): L[i] = c2 if b == "1" else K[u]
    return L


def solve_text(seq, lm, rnd, part, forced=None):
    """Part 1: the base solve; part 2 (and part 3, the baseline of part 2): returns score, letters, extra info."""
    if part == 1:
        s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
        return dict(score=s, L=read(seq, K, lm), tw=[])
    if forced:
        s, K, two = solve2(seq, lm, rnd, forced)
        return dict(score=s, L=read(seq, K, lm, two, forced), tw=forced)
    s0, K0, _ = solve2(seq, lm, rnd)
    tw = select_units(seq, K0, lm)
    if not tw: return dict(score=s0, L=read(seq, K0, lm), tw=[], base=s0, baseL=read(seq, K0, lm))
    s, K, two = solve2(seq, lm, rnd, tw)
    return dict(score=s, L=read(seq, K, lm, two, tw), tw=tw, base=s0, baseL=read(seq, K0, lm))


def top_glyphs(gp, n):
    c = collections.Counter(g for pg in gp for w in pg for g in w)
    return [g for g, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:n]]


def shared_pairs(tpages, truth):
    units = [u for pg in tpages for w in pg for u in w]; c = collections.Counter(zip(units, truth)); rank = [k for k, _ in c.most_common()]
    used, pairs, letters = set(), [], set()
    for a in rank:
        if len(pairs) == 4: break
        if a in used or a[1] in letters: continue
        for b in rank:
            if b in used or b == a or b[0][0] != a[0][0] or b[1] in letters or b[1] == a[1]: continue
            pairs.append((a, b)); used |= {a, b}; letters |= {a[1], b[1]}; break
    return [(a[0], b[0], a[1], b[1]) for a, b in pairs]


STRIP = re.compile(r"\d")


def align(tpages, bp, truth, shared=(), mp=None):
    """T423's alignment: a letter counts only where the word's blind split equals the true one (variant digits ignored).
    Returns per blind unit token the true letter or None, and whether that unit is a shared one."""
    mg = (lambda s: "".join(mp.get(g, g) for g in H.G.findall(s))) if mp else (lambda s: s)
    tt, fl, it = [], [], iter(truth)
    for tpg, bpg in zip(tpages, bp):
        for tw, bw in zip(tpg, bpg):
            ys = [next(it) for _ in tw]
            same = [mg(u[1]) for u in tw] == [STRIP.sub("", u[1]) for u in bw]
            tt += ys if same else [None] * len(bw); fl += [u in shared for u in tw] if same else [False] * len(bw)
    return tt, fl


def gate_job(spec):
    arm, n, seed = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEEDTAG}-gate-{arm}-{n}-{seed}")
    tpages, truth, _, _ = O.parse(repo); part = 2 if arm.startswith("shared") or arm == "unshared" else 1; shared = (); pairs = []
    if arm.startswith("shared"):
        pairs = shared_pairs(tpages, truth); rw = {p[1]: p[0] for p in pairs}; shared = tuple(p[0] for p in pairs)
        tpages = [[tuple(rw.get(u, u) for u in w) for w in pg] for pg in tpages]
    gp = [[tuple(H.G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
    if arm in ("split-merge", "split"):
        sp = {g: (f"{g}0", f"{g}1") for g in top_glyphs(gp, n)}
        gp = [[tuple(g for x in w for g in ((rnd.choice(sp[x]),) if x in sp else (x,))) for w in pg] for pg in gp]
        if arm == "split-merge": gp = merge_pages(gp, {v: g for g, vs in sp.items() for v in vs})
    elif arm == "falsemerge": gp = merge_pages(gp, CFGS[n])
    bp = H.segment(gp, "mdl", rnd); lm = O.lm_from(bible_letters(bib, "Latin", "tail")); seq, nt = C.stream(bp)
    forced = None
    if arm == "shared-oracle":
        c = collections.Counter(t for pg in bp for w in pg for t in w); tid = {t: i for i, t in enumerate(sorted((t for t in c if c[t] >= S.MINCOUNT), key=lambda t: (-c[t], t)))}
        al = {x: i for i, x in enumerate(lm.al)}
        forced = [(min(i for t, i in tid.items() if t[1] == ua[1]), al[lb.translate(O.NORM)]) for ua, _, _, lb in pairs]
    r = solve_text(seq, lm, rnd, part, forced); tt, fl = align(tpages, bp, truth, shared, CFGS[n] if arm == "falsemerge" else None)
    nrm = lambda x, y: x >= 0 and y is not None and lm.al[x].translate(O.NORM) == y.translate(O.NORM)
    mpf = CFGS[n] if arm == "falsemerge" else None; mgf = (lambda s: "".join(mpf.get(g, g) for g in H.G.findall(s))) if mpf else (lambda s: s)
    out = dict(arm=arm, n=n, seed=seed, order=lm.order, types=nt, tw=r["tw"], text="".join(lm.al[x] if x >= 0 else "." for x in r["L"][:400]),
               acc=sum(nrm(x, y) for x, y in zip(r["L"], tt)) / len(truth),
               split_match=sum(1 for tpg, bpg in zip(tpages, bp) for tw, bw in zip(tpg, bpg) if [mgf(u[1]) for u in tw] == [STRIP.sub("", u[1]) for u in bw]) / sum(len(pg) for pg in tpages))
    if part == 2:
        nsh = sum(fl); out.update(shared_tokens=nsh, shared_acc=sum(nrm(x, y) for x, y, f in zip(r["L"], tt, fl) if f) / max(nsh, 1))
        if "baseL" in r: out.update(base_acc=sum(nrm(x, y) for x, y in zip(r["baseL"], tt)) / len(truth), base_shared_acc=sum(nrm(x, y) for x, y, f in zip(r["baseL"], tt, fl) if f) / max(nsh, 1))
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return out


def vjob(spec):
    part, cfg, kind, lang, layout = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"{SEEDTAG}-{part}-{cfg}-{kind}-{lang}-{layout}")
    lm = O.lm_from(bible_letters(bib, lang, "tail"))
    pages = C.text_pages(repo, "timm") if layout == "N" else C.layout_pages(repo, layout)
    cp = H.segment(merge_pages(pages, CFGS.get(cfg)), "mdl", random.Random(f"{SEEDTAG}-seg-{part}-{cfg}-{layout}")); truth = None
    if kind == "control": cp, truth = C.control(cp, bible_letters(bib, lang, "head"), lm, rnd)
    out = {}
    for order, pg in (("real", cp), ("shuffled", C.shuffle_words(cp, rnd))):
        seq, nt = C.stream(pg); r = solve_text(seq, lm, rnd, part)
        out[order] = dict(score=r["score"], types=nt, known=sum(t >= 0 for t in seq) / len(seq), tw=r["tw"], base=r.get("base"), text="".join(lm.al[x] if x >= 0 else "." for x in r["L"][:400]))
        if order == "real" and truth: out["acc"] = sum(1 for x, y in zip(r["L"], truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in r["L"]), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    row = dict(part=part, cfg=cfg, kind=kind, lang=lang, layout=layout, order=lm.order, gain=out["real"]["score"] - out["shuffled"]["score"], **out)
    if part == 2: row["gain_base"] = out["real"]["base"] - out["shuffled"]["base"]
    return row


def gate_rows(od, name): return S.load(od / name)
def med(rows, **kw): return statistics.median(r["acc"] for r in rows if all(r[k] == v for k, v in kw.items())) if any(all(r[k] == v for k, v in kw.items()) for r in rows) else None


def gate1_ok(od, cfg):
    m = med(gate_rows(od, "gate1.jsonl"), arm="split-merge", n=GATE_N[cfg]); return m is not None and m >= BAR


def gate2_ok(od):
    rs = gate_rows(od, "gate2.jsonl"); a = [r for r in rs if r["arm"] == "shared"]
    if len(a) < NSEED: return False
    m = lambda k: statistics.median(r[k] for r in a)
    return m("acc") >= BAR and m("shared_acc") >= BAR and m("base_shared_acc") < BAR and m("shared_acc") >= m("base_shared_acc") + .15


def candidate(ctl, vo):
    sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9); cand = []
    for lay in "AB":
        rs = sorted((r for r in vo if r["layout"] == lay and r["lang"] != "Arabic"), key=sh, reverse=True)
        if rs and sh(rs[0]) >= .5 and (len(rs) == 1 or sh(rs[0]) - sh(rs[1]) >= .2): cand.append(f"{lay} {rs[0]['lang']} {sh(rs[0]):.2f}")
    return cand


def rows_of(od, name, part, cfg, kind):
    return [r for r in S.load(od / name) if r["part"] == part and r["cfg"] == cfg and r["kind"] == kind]


def phase_vjob(od, part, cfg, kind, workers):
    name = {"control": "control", "voynich": "voynich", "timm": "timm"}[kind] + f"{part}.jsonl"
    if kind == "control": langs, lay = H.LANGS, ["B"]
    else:
        ctl = {r["lang"]: r for r in rows_of(od, f"control{part}.jsonl", part, cfg, "control")}
        if not ctl: print(f"stop: no control rows for part {part} {cfg}", file=sys.stderr); return
        langs, lay = [lg for lg, r in ctl.items() if r["acc"] >= SOLVABLE], "N" if kind == "timm" else "AB"
        if kind == "timm":
            vo = rows_of(od, f"voynich{part}.jsonl", part, cfg, "voynich")
            if not candidate(ctl, vo): print(f"skip: part {part} {cfg} is not a candidate, no Timm check", file=sys.stderr); return
    specs = [(part, cfg, kind, lg, L) for lg in langs for L in lay]
    H.run(vjob, specs, lambda r: (r["part"], r["cfg"], r["kind"], r["lang"], r["layout"]), workers, od / name)


def summary(od, part, cfg):
    ctl = {r["lang"]: r for r in rows_of(od, f"control{part}.jsonl", part, cfg, "control")}; vo = rows_of(od, f"voynich{part}.jsonl", part, cfg, "voynich")
    if not ctl: return dict(cfg=cfg, part=part, verdict="not run")
    nsolv = sum(r["acc"] >= SOLVABLE for r in ctl.values()); cand = candidate(ctl, vo) if vo else []
    sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9)
    best = {lay: max(((sh(r), r["lang"]) for r in vo if r["layout"] == lay and r["lang"] != "Arabic"), default=None) for lay in "AB"}
    verdict = ("candidate: " + ", ".join(cand)) if cand else ("refuted" if nsolv >= 8 and vo else "undecided")
    return dict(cfg=cfg, part=part, solvable=nsolv, controls=len(ctl), best=best, verdict=verdict)


def report(od):
    md = ["## T473 run summary (rows only; the README judges)\n"]
    g1 = gate_rows(od, "gate1.jsonl")
    if g1:
        md += ["### Part 1 gate and diagnostics (Naibbe accuracy, median of 3 seeds)\n", "| Arm | N | Median acc | Min-max |", "|---|---|---:|---|"]
        for arm, n in sorted({(r["arm"], r["n"]) for r in g1}, key=str):
            a = [r["acc"] for r in g1 if r["arm"] == arm and r["n"] == n]; md.append(f"| {arm} | {n} | {statistics.median(a):.3f} | {min(a):.3f}-{max(a):.3f} |")
    g2 = gate_rows(od, "gate2.jsonl")
    if g2:
        md += ["\n### Part 2 gate and diagnostic (Naibbe)\n", "| Arm | Overall acc | Shared-token acc | Standard solve overall | Standard solve shared-token | Units chosen |", "|---|---:|---:|---:|---:|---|"]
        for arm in ("shared", "unshared", "shared-oracle"):
            a = [r for r in g2 if r["arm"] == arm]
            bs = lambda k: f"{statistics.median(r[k] for r in a):.3f}" if "base_acc" in a[0] else "-"
            if a: md.append(f"| {arm} | {statistics.median(r['acc'] for r in a):.3f} | {statistics.median(r['shared_acc'] for r in a):.3f} | {bs('base_acc')} | {bs('base_shared_acc')} | {[r['tw'] for r in a][0]} |")
        md.append(f"\nPart 2 gate: {'pass' if gate2_ok(od) else 'fail'}")
    for part, cfgs in ((1, list(CFGS)), (2, ["tv"])):
        for cfg in cfgs:
            s = summary(od, part, cfg)
            if s["verdict"] != "not run": md.append(f"- part {part} {cfg}: solvable {s['solvable']} of {s['controls']}, best share {s['best']}, verdict {s['verdict']}")
    (od / "t473_rows.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES, S.RESTARTS = int(sys.argv[8]), int(sys.argv[9]); H.ARGS = (repo, bib, dl); C.ARGS = H.ARGS; O.ARGS = H.ARGS
    od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl)); name, _, cfg = phase.partition(":")
    if phase == "gate1":
        specs = [("split-merge", n, k) for n in (4, 1) for k in range(NSEED)] + [("split", 4, k) for k in range(NSEED)] + [("falsemerge", "all4", k) for k in range(NSEED)] + [("falsemerge", "kt", k) for k in range(NSEED)]
        H.run(gate_job, specs, lambda r: (r["arm"], r["n"], r["seed"]), workers, od / "gate1.jsonl")
    elif phase == "gate2":
        specs = [(arm, 0, k) for arm in ("shared", "unshared", "shared-oracle") for k in range(NSEED)]
        H.run(gate_job, specs, lambda r: (r["arm"], r["n"], r["seed"]), workers, od / "gate2.jsonl")
    elif name in ("control1", "voynich1", "timm1"):
        if gate1_ok(od, cfg): phase_vjob(od, 1, cfg, name[:-1], workers)
        else: print(f"control-failed: part 1 {cfg} gate did not pass; not run", file=sys.stderr)
    elif phase in ("control2", "voynich2", "timm2"):
        if gate2_ok(od): phase_vjob(od, 2, "tv", phase[:-1], workers)
        else: print("control-failed: part 2 gate did not pass; not run", file=sys.stderr)
    elif phase == "report": report(od)
    if phase != "report" and os.environ.get("T473_REPORT") == "1": report(od)

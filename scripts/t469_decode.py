"""T469: T538's word-halves pipeline on four transforms of the text. See results/t469/plan.md.
Usage: t469_decode.py REPO DL OUTDIR PHASE [VARIANT ...]
PHASE: design | smoke | inputs | naibbe | control | voynich | timm | report. REPO is voynich-research, DL holds bible/.
Env: VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001."""
import array, collections, hashlib, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t423_halves_solve as H  # noqa: E402
LAYOUT_PAGES = H.C.layout_pages  # saved first: importing t381 replaces it with its m->r loader
import t381_clean_decode as P  # noqa: E402

C, O, S, G = H.C, H.O, H.S, H.G
VARIANTS = ("rev", "mirror", "mr", "kt")
MOVES, RESTARTS, WORKERS, NWORDS = 1_000_000, 128, 4, 23000
PARSE, TEXT_PAGES = O.parse, C.text_pages
C.layout_pages = LAYOUT_PAGES
REPO = DL = None


def undo(variant, words, start):
    """One line of glyph-tuple words with the variant's transform taken back off."""
    if variant == "rev": return [tuple(w[::-1]) for w in words]
    if variant == "mirror": return [tuple(w[::-1]) for w in words[::-1]]
    if variant in ("mr", "kt"): return P.clean_words(words, start, "clean" if variant == "mr" else "kt")
    return [tuple(w) for w in words]


def shares():
    """ZL B shares of the gallows forms, on paragraph first lines and elsewhere."""
    out = {}
    for first in (True, False):
        c = collections.Counter(g for lg, _, ws, start, _ in C.T.zl_lines(REPO) if lg == "B" and start == first for w in ws for g in w)
        for base, forms in (("k", ("k", "t", "p", "f")), ("ckh", ("ckh", "cth", "cph", "cfh"))):
            forms = forms if first else forms[:2]
            out[(base, first)] = (forms, [c[f] for f in forms])
    return out


def plant(variant, words, start, rnd, sh):
    """The forward transform: how the scribe would have written one line of the cipher."""
    if variant in ("rev", "mirror"): return undo(variant, words, start)
    ws = [list(w) for w in words]
    if variant == "kt":
        ws = [[rnd.choices(*sh[(g, start)])[0] if g in ("k", "ckh") else g for g in w] for w in ws]
    if len(ws[-1]) >= 2 and ws[-1][-1] == "r": ws[-1][-1] = "m"
    return [tuple(w) for w in ws]


def naibbe_words():
    """Naibbe words as unit lists [(role, glyph tuple)] with the letters each unit writes."""
    pages, truth, _, _ = PARSE(REPO); words, letters, i = [], [], 0
    for pg in pages:
        for w in pg:
            us = [(r, tuple(G.findall(s))) for r, s in w]
            assert tuple(g for _, u in us for g in u) == tuple(G.findall("".join(s for _, s in w)))
            words.append(us); letters.append(list(truth[i:i + len(w)])); i += len(w)
    return words, letters


def lines():
    """Naibbe words cut into lines with ZL B's line lengths and paragraph starts, cycled."""
    shape = [(len(ws), start) for lg, _, ws, start, _ in C.T.zl_lines(REPO) if lg == "B" and ws]
    words, letters = naibbe_words(); i = k = 0
    while i < len(words):
        n, start = shape[k % len(shape)]; k += 1
        yield words[i:i + n], letters[i:i + n], start
        i += n


def regroup(new, units):
    """Puts unit boundaries back on a word whose glyphs changed one for one."""
    out, i = [], 0
    for r, u in units: out.append((r, tuple(new[i:i + len(u)]))); i += len(u)
    assert i == len(new)
    return out


def change(fn, words, letters, variant):
    flat = [[g for _, u in w for g in u] for w in words]; new = fn(flat)
    if variant in ("rev", "mirror"):
        out = [[(r, u[::-1]) for r, u in w[::-1]] for w in words]; lt = [y[::-1] for y in letters]
        if variant == "mirror": out, lt = out[::-1], lt[::-1]
        assert [tuple(g for _, u in w for g in u) for w in out] == new
        return out, lt
    return [regroup(n, w) for n, w in zip(new, words)], letters


def arm_words(arm, variant):
    """arm: undone or raw. The cipher is Naibbe as the variant's inventory allows it; raw is the cipher with the transform planted,
    undone is raw with it taken back."""
    rnd, sh = random.Random(f"469-plant-{variant}"), shares() if variant == "kt" else None
    W, L, changed, n = [], [], 0, 0
    for words, letters, start in lines():
        if variant in ("mr", "kt"): words, letters = change(lambda f: undo(variant, f, start), words, letters, variant)
        raw, rl = change(lambda f: plant(variant, f, start, rnd, sh), words, letters, variant)
        back, bl = change(lambda f: undo(variant, f, start), raw, rl, variant)
        assert back == words and bl == letters, "undo does not restore the cipher"
        if variant == "mirror": changed += sum(a != b for a, b in zip(raw[::-1], words))
        else: changed += sum(a != b for a, b in zip(raw, words))
        n += len(words)
        W += back if arm == "undone" else raw; L += bl if arm == "undone" else rl
    tw = [tuple((r, "".join(u)) for r, u in w) for w in W]
    return [tw[k:k + 250] for k in range(0, len(tw), 250)], [y for ys in L for y in ys], changed / n


def variant_layout(variant):
    def pages(repo, layout):
        by = collections.defaultdict(list)
        for lg, page, words, start, _ in C.T.zl_lines(repo):
            if lg == layout and words: by[page] += undo(variant, words, start)
        return list(by.values())
    return pages


def variant_text(variant):
    """Timm text with the variant's transform taken off, line by line (no paragraph starts)."""
    def pages(repo, kind, n=23000, per=250):
        ws = []
        for l in open(repo / "voynich_phase6/data/timm_generated_text.txt"):
            if l.startswith("#"): continue
            line = [tuple(G.findall(w)) for w in l.split() if w.isalpha()]
            if line: ws += undo(variant, line, False)
        return [ws[:n][i:i + per] for i in range(0, len(ws[:n]), per)]
    return pages


def init(repo, dl, restarts=RESTARTS):
    global REPO, DL
    REPO, DL = Path(repo), Path(dl); args = (REPO, DL / "bible", DL); mx.setup(str(REPO), str(DL))
    H.init(args, MOVES, restarts)


def job(spec):
    """spec: (kind, variant, arm or language, seed or layout)."""
    kind, variant, a, b = spec
    if kind == "naibbe":
        pages, truth, _ = arm_words(a, "rev" if variant == "original" else variant)
        O.parse = lambda repo: (pages, truth, "", {})
        try: r = H.naibbe_job(("mdl", b))
        finally: O.parse = PARSE
        return dict(variant=variant, arm=a, **r)
    C.layout_pages, C.text_pages = variant_layout(variant), variant_text(variant)
    try: return dict(variant=variant, **H.job((kind, "mdl", a, b)))
    finally: C.layout_pages, C.text_pages = LAYOUT_PAGES, TEXT_PAGES


def naibbe_specs(variants):
    """For rev and mirror, undone is the untouched Naibbe cipher, so one 'original' arm serves both."""
    arms = [("original", "undone")] if set(variants) & {"rev", "mirror"} else []
    for v in variants: arms += [(v, "raw")] if v in ("rev", "mirror") else [(v, "undone"), (v, "raw")]
    return [("naibbe", v, a, k) for v, a in arms for k in range(H.NSEEDS)]


def key(r): return (r["kind"], r["variant"], r["arm"], r["seed"]) if r["kind"] == "naibbe" else (r["kind"], r["variant"], r["lang"], r["layout"])


def load(path): return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


def run(specs, path):
    done = {key(r) for r in load(path)}; todo = [s for s in specs if s not in done]
    with ProcessPoolExecutor(WORKERS, initializer=init, initargs=(REPO, DL)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(*key(r), f"acc {r['acc']:.3f}" if "acc" in r else "", f"gain {r['gain']:+.4f}" if "gain" in r else "", file=sys.stderr, flush=True)


def naibbe_gate(od, variant):
    rs = load(od / "naibbe.jsonl")
    und = [r["acc"] for r in rs if r["arm"] == "undone" and r["variant"] == ("original" if variant in ("rev", "mirror") else variant)]
    raw = [r["acc"] for r in rs if r["arm"] == "raw" and r["variant"] == variant]
    if len(und) != H.NSEEDS or len(raw) != H.NSEEDS: return None
    u, w = statistics.median(und), statistics.median(raw)
    return dict(undone=u, raw=w, undone_all=und, raw_all=raw, passed=u >= H.READ_BAR and w < H.READ_BAR)


def judge(od, variant):
    ctl = {r["lang"]: r for r in load(od / "control.jsonl") if r["variant"] == variant}
    vo = [r for r in load(od / "voynich.jsonl") if r["variant"] == variant]
    nsolv = sum(r["acc"] >= H.SOLVABLE for r in ctl.values())
    sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9)
    cand, best = [], {}
    for lay in "AB":
        rs = sorted((r for r in vo if r["layout"] == lay and r["lang"] != "Arabic"), key=sh, reverse=True)
        if not rs: continue
        lead = sh(rs[0]) - sh(rs[1]) if len(rs) > 1 else float("inf")
        best[lay] = (rs[0]["lang"], sh(rs[0]), rs[1]["lang"] if len(rs) > 1 else "-", sh(rs[1]) if len(rs) > 1 else 0.0)
        if sh(rs[0]) >= .5 and lead >= .2: cand.append((lay, rs[0]["lang"], sh(rs[0])))
    gate = naibbe_gate(od, variant)
    complete = len(ctl) == len(S.LANGS) and len(vo) == 2 * nsolv
    if gate is None: verdict = "pending"
    elif not gate["passed"]: verdict = "control-failed"
    elif not complete: verdict = "pending"
    else: verdict = "candidate" if cand else "refuted" if nsolv >= 8 else "undecided"
    return dict(gate=gate, ctl=ctl, vo=vo, nsolv=nsolv, cand=cand, best=best, verdict=verdict, share=sh)


def report(od):
    md = ["## T469 tables\n", "### Positive control: Naibbe, letters recovered (median of 3 seeds)\n",
          "| Variant | Undone | Not undone | Passes |", "|---|---:|---:|---|"]
    J = {v: judge(od, v) for v in VARIANTS}
    for v, j in J.items():
        g = j["gate"]
        if g: md.append(f"| {v} | {g['undone']:.3f} ({min(g['undone_all']):.3f}-{max(g['undone_all']):.3f}) | {g['raw']:.3f} "
                        f"({min(g['raw_all']):.3f}-{max(g['raw_all']):.3f}) | {'yes' if g['passed'] else 'no'} |")
    md += ["\n### Per variant\n", "| Variant | Solvable controls | Best A (share), next | Best B (share), next | Verdict |", "|---|---:|---|---|---|"]
    fmt = lambda b: f"{b[0]} {b[1]:.3f}, {b[2]} {b[3]:.3f}" if b else "-"
    for v, j in J.items():
        md.append(f"| {v} | {f'{j[chr(110) + chr(115) + chr(111) + chr(108) + chr(118)]} of {len(j[chr(99) + chr(116) + chr(108)])}' if j['ctl'] else '-'} "
                  f"| {fmt(j['best'].get('A'))} | {fmt(j['best'].get('B'))} | {j['verdict']} |")
    for v, j in J.items():
        if not j["ctl"]: continue
        md += [f"\n### {v}: language controls, letters recovered\n", "| Language | Accuracy | Gain |", "|---|---:|---:|"]
        md += [f"| {l} | {r['acc']:.3f} | {r['gain']:+.4f} |" for l, r in j["ctl"].items()]
        if j["vo"]:
            md += [f"\n### {v}: Voynich with the transform undone\n", "| Layout | Language | Gain | Share | Text |", "|---|---|---:|---:|---|"]
            md += [f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | {j['share'](r):.3f} | `{r['real']['text'][:60]}` |"
                   for r in sorted(j["vo"], key=lambda r: -j["share"](r))]
    tm = load(od / "timm.jsonl")
    if tm:
        md += ["\n### Timm false-alarm check\n", "| Variant | Language | Share |", "|---|---|---:|"]
        md += [f"| {r['variant']} | {r['lang']} | {J[r['variant']]['share'](r):.3f} |" for r in tm]
    (od / "tables.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


def input_hash(spec):
    """Hash of everything the job hands the solver, without solving."""
    seen = []

    def fake(toks, prev, lm, rnd, autokey, *a):
        seen.append(hashlib.sha256(json.dumps([toks, prev, lm.freq, lm.pf, rnd.getrandbits(63)]).encode() + array.array("d", lm.lp).tobytes()).hexdigest())
        return 0.0, [0] * (max(toks) + 1), [0]
    real, S.solve = S.solve, fake
    try: job(spec)
    finally: S.solve = real
    return hashlib.sha256("".join(seen).encode()).hexdigest()[:16]


class Timed:
    def __init__(self, fn): self.fn, self.s = fn, []

    def __call__(self, *a):
        t = time.monotonic(); r = self.fn(*a); self.s.append(time.monotonic() - t); return r


def smoke_job(spec):
    S.solve = t = Timed(S.solve); t0 = time.monotonic(); job(spec)
    return spec, sum(t.s), time.monotonic() - t0 - sum(t.s)


if __name__ == "__main__":
    repo, dl, od, phase = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
    variants = sys.argv[5:] or list(VARIANTS); assert set(variants) <= set(VARIANTS)
    assert S.ORDER == 5 and os.environ["VOYNICH_INIT_NOISE"] == "0.001" and S.RUST and not os.environ.get("VOYNICH_APPROX")
    init(repo, dl); od.mkdir(parents=True, exist_ok=True)
    if phase == "design":
        for L in "AB": assert variant_layout(None)(REPO, L) == LAYOUT_PAGES(REPO, L), "loader differs from T538's"
        print("loader matches T538's on layouts A and B")
        for v in variants:
            raw, truth, share = arm_words("raw", v)
            print(f"{v}: Naibbe words {sum(map(len, raw))}, letters {len(truth)}, words the plant changes {share:.4f}")
            for L in "AB":
                a, b = [w for p in LAYOUT_PAGES(REPO, L) for w in p], [w for p in variant_layout(v)(REPO, L) for w in p]
                print(f"  ZL {L}: {len(a)} words, {sum(collections.Counter(a).values()) - sum((collections.Counter(a) & collections.Counter(b)).values())} changed by the undo (multiset)")
    elif phase == "smoke":
        specs = [("naibbe", "original", "undone", 0), ("control", "rev", "Italian", "B"), ("control", "mirror", "German", "B"), ("naibbe", "mirror", "raw", 0)]
        with ProcessPoolExecutor(WORKERS, initializer=init, initargs=(REPO, DL, 4)) as ex:
            for spec, solve, rest in ex.map(smoke_job, specs): print(*spec, f"solve {solve:.1f}s at 4 restarts, other {rest:.1f}s", flush=True)
    elif phase == "inputs":
        specs = naibbe_specs(variants) + [("control", v, "Latin", "B") for v in variants] + [("voynich", v, "Latin", L) for v in variants for L in "AB"]
        for s in specs: print(*s, input_hash(s), flush=True)
    elif phase == "naibbe": run(naibbe_specs(variants), od / "naibbe.jsonl")
    elif phase in ("control", "voynich", "timm"):
        passed = [v for v in variants if (naibbe_gate(od, v) or {}).get("passed")]
        print("variants past the positive control:", *passed, file=sys.stderr)
        if phase == "control": specs = [("control", v, l, "B") for v in passed for l in S.LANGS]
        elif phase == "voynich":
            specs = [("voynich", v, r["lang"], L) for v in passed for r in load(od / "control.jsonl") if r["variant"] == v and r["acc"] >= H.SOLVABLE for L in "AB"]
        else:
            specs = [("timm", v, l, "N") for v in passed if judge(od, v)["cand"] for l, r in judge(od, v)["ctl"].items() if r["acc"] >= H.SOLVABLE]
        run(specs, od / f"{phase}.jsonl")
    elif phase == "report": report(od)
    else: sys.exit("unknown phase")

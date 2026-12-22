"""T470: long and short signs, on T423's blind word halves.
The plaintext alphabet is the letters plus 10 word endings (2-3 letters, used at word end) and 10 letter pairs, each one symbol,
counted on the Bible training words. Model, segmenter and solver are T423's with an order-4 symbol model. Accuracy is scored on
letters after expanding each symbol (longest common subsequence over the longer length, per token). See results/t470/plan.md.
Phases: gate (Latin and Italian control, real order only), control, voynich, timm, report.
Usage: t470_long_signs.py REPO BIBLES WORK DL OUTDIR WORKERS PHASE [MOVES [RESTARTS]]   (needs VOYNICH_ANNEAL)"""
import collections, json, os, random, resource, sys, time
from pathlib import Path
os.environ.setdefault("VOYNICH_ORDER", "4")
sys.path.insert(0, str(Path(__file__).parent))
import t423_halves_solve as H  # noqa: E402
import t346_decode as D  # noqa: E402

C, O, S, mx = H.C, H.O, H.S, H.mx
SEG, GATE = "mdl", ("Latin", "Italian")
NLONG = int(os.environ.get("T470_NLONG", "10"))  # 0: letters only, an exploratory baseline


def words_of(bib, lang):
    """Cleaned Bible words: held-out head, training tail."""
    ws = [D.clean(w) for w in D.bible_u(bib, lang)]; ws = [w for w in ws if w]
    return ws[:D.HOLD], ws[D.HOLD:]


def long_signs(words):
    ends = collections.Counter(w[-k:] for w in words for k in (2, 3) if len(w) >= k)
    ends = [e for e, _ in ends.most_common(NLONG)]
    pairs = collections.Counter(w[i:i + 2] for w in words for i in range(len(w) - 1))
    return ends, [p for p, _ in pairs.most_common() if p not in ends][:NLONG]


def tokenize(word, ends, pairs):
    end = max((e for e in ends if word.endswith(e)), key=len, default="")
    stem, out, i = word[:len(word) - len(end)], [], 0
    while i < len(stem):
        k = 2 if stem[i:i + 2] in pairs else 1
        out.append(stem[i:i + k]); i += k
    return out + [end] if end else out


def lcs(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        prev = 0
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], prev + 1 if x == y else max(row[j], row[j - 1])
    return row[-1]


def model_score(seq, syms, lm):
    """The solver's per-ngram score of a given symbol sequence, over the same windows it scores."""
    ix = {c: i for i, c in enumerate(lm.al)}; n = lm.order; tot, k = 0.0, 0
    for i in range(n - 1, len(seq)):
        if min(seq[i - n + 1:i + 1]) < 0: continue
        h = 0
        for y in syms[i - n + 1:i + 1]: h = h * lm.A + ix[y]
        tot += lm.lp[h]; k += 1
    return tot / max(k, 1)


def save_lines(path, repo, cp):
    """Control ciphertext as one JSON line per manuscript line, each word a list of glyphs."""
    T = C.T; lens = collections.defaultdict(list)
    for p in T.build(T.zl_lines(repo), "B", T.headers(repo)): lens[p["page"]] += [len(l) for l in p["lines"]]
    with open(path, "w") as f:
        for pg, ln in zip(cp, lens.values()):
            it = iter(pg)
            for n in ln:
                line = [H.G.findall("".join(u[1] for u in w)) for _, w in zip(range(n), it)]
                if line: f.write(json.dumps(line) + "\n")


def job(spec):
    kind, lang, layout = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"470-{kind}-{lang}-{layout}")
    head, tail = words_of(bib, lang); ends, pairs = long_signs(tail); ps = set(pairs)
    lm = O.lm_from([s for w in tail for s in tokenize(w, ends, ps)]); lm.order = getattr(lm, "order", 3); assert lm.order == S.ORDER
    pages = C.text_pages(repo, "timm") if layout == "N" else C.layout_pages(repo, layout)
    cp = H.segment(pages, SEG, random.Random(f"{H.SEED}-seg-{layout}")); truth = None
    if kind in ("gate", "control"):
        plain = [s for w in head for s in tokenize(w, ends, ps)]; cp, truth = C.control(cp, plain, lm, rnd)
        if kind == "gate": save_lines(Path(os.environ["T470_OUT"]) / f"control_{lang}.lines.jsonl", repo, cp)
    runs = [("real", cp)] + ([] if kind == "gate" else [("shuffled", C.shuffle_words(cp, rnd))])
    out = {}
    for order, pg in runs:
        seq, nt = C.stream(pg); t0 = time.time(); c0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
        c1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        L = [lm.al[K[t]] if t >= 0 else "." for t in seq]
        out[order] = dict(score=s, types=nt, known=sum(t >= 0 for t in seq) / len(seq), text="".join(L)[:400],
                          wall=time.time() - t0, cpu=c1.ru_utime + c1.ru_stime - c0.ru_utime - c0.ru_stime)
        if order == "real" and truth:
            known = [(x, y) for x, y, t in zip(L, truth, seq) if t >= 0]
            out["acc"] = sum(lcs(x, y) for x, y in known) / sum(max(len(x), len(y)) for x, y in known)
            out["sym_acc"] = sum(x == y for x, y in known) / len(known)
            out["truth_score"] = model_score(seq, truth, lm)
            out["solved_check"] = model_score(seq, L, lm)  # must equal the solver's score
            out["long_share"] = sum(len(y) > 1 for y in truth) / len(truth)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    gain = out["real"]["score"] - out["shuffled"]["score"] if "shuffled" in out else None
    return dict(kind=kind, lang=lang, layout=layout, moves=S.MOVES, restarts=S.RESTARTS, order=lm.order, A=lm.A, ends=ends, pairs=pairs, **({} if gain is None else {"gain": gain}), **out)


def run(kind, specs, workers, od, name):
    H.run(job, specs, lambda r: (r["kind"], r["lang"], r["layout"]), workers, od / f"{name}.jsonl")


def report(od):
    md = ["## T470: long and short signs on blind word halves\n"]
    for f in sorted(od.glob("gate*.jsonl")):
        rs = S.load(f)
        if not rs: continue
        md += [f"### Gate, {rs[0]['restarts']} restarts x {rs[0]['moves']:,} moves, order {rs[0]['order']}\n",
               "| Language | Symbols | Long tokens | Letters read | Exact symbols | Solved score | Truth score | Solve wall s | Solve CPU s |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        md += [f"| {r['lang']} | {r['A']} | {r['long_share']:.0%} | {r['acc']:.3f} | {r['sym_acc']:.3f} | {r['real']['score']:.3f} | {r['truth_score']:.3f} | "
               f"{r['real']['wall']:.0f} | {r['real']['cpu']:.0f} |" for r in rs]
        md += [""] + [f"- {r['lang']} endings {' '.join(r['ends'])}; pairs {' '.join(r['pairs'])}" for r in rs]
        md += [f"- {r['lang']} decode: `{r['real']['text'][:100]}`" for r in rs] + [""]
    gates = [r for f in od.glob("gate*.jsonl") for r in S.load(f)]
    if len({(r["moves"], r["restarts"]) for r in gates}) == 2 and max(r["acc"] for r in gates) < H.SOLVABLE:
        md.append(f"Verdict: control-failed (best {max(r['acc'] for r in gates):.3f} < {H.SOLVABLE} at both settings). "
                  "The other languages, the Voynich and Timm's text were not run.\n")
    base = [(f, r) for f in sorted(od.glob("exploratory_*/gate*.jsonl")) for r in S.load(f)]
    if base:
        md += ["### Exploratory, run after the gate failed: the same control with letters only (no long signs)\n",
               "| Language | Restarts x moves | Letters read | Solved score | Truth score |", "|---|---|---:|---:|---:|"]
        md += [f"| {r['lang']} | {r['restarts']} x {r['moves']:,} | {r['acc']:.3f} | {r['real']['score']:.3f} | {r['truth_score']:.3f} |" for _, r in base] + [""]
    ctl = {r["lang"]: r for r in S.load(od / "control.jsonl")}
    if ctl:
        md += ["### Controls, 16 languages\n", "| Language | Letters read | Gain |", "|---|---:|---:|"]
        md += [f"| {k} | {r['acc']:.0%} | {r['gain']:+.4f} |" for k, r in ctl.items()]
        nsolv = sum(r["acc"] >= H.SOLVABLE for r in ctl.values())
        sh = lambda r: r["gain"] / max(ctl[r["lang"]]["gain"], 1e-9)
        for name, lays in (("voynich", "AB"), ("timm", "N")):
            vo = S.load(od / f"{name}.jsonl")
            if not vo: continue
            md += [f"\n### {name.capitalize()}\n", "| Layout | Language | Gain | Share | Text |", "|---|---|---:|---:|---|"]
            md += [f"| {r['layout']} | {r['lang']} | {r['gain']:+.4f} | {sh(r):.2f} | `{r['real']['text'][:60]}` |" for r in sorted(vo, key=lambda r: -sh(r))]
            cand = []
            for lay in lays:
                rs = sorted((r for r in vo if r["layout"] == lay and r["lang"] != "Arabic"), key=sh, reverse=True)
                if rs and sh(rs[0]) >= .5 and (len(rs) == 1 or sh(rs[0]) - sh(rs[1]) >= .2): cand.append(f"{lay} {rs[0]['lang']} {sh(rs[0]):.2f}")
            if name == "timm": v = "false alarm: " + ", ".join(cand) if cand else "no false alarm"
            else: v = "candidate: " + ", ".join(cand) if cand else "refuted" if nsolv >= 8 else "undecided: fewer than 8 solvable languages"
            md.append(f"\n{name.capitalize()} verdict: {v} ({nsolv} solvable)\n")
    (od / "t470.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    os.environ["T470_OUT"] = str(od)
    if phase != "report": assert S.RUST, "set VOYNICH_ANNEAL to the solver binary"
    if phase == "gate": run("gate", [("gate", lg, "B") for lg in GATE], workers, od, f"gate_{S.MOVES // 1_000_000}m{S.RESTARTS}")
    elif phase == "control": run("control", [("control", lg, "B") for lg in H.LANGS], workers, od, "control")
    elif phase in ("voynich", "timm"):
        ok = [r["lang"] for r in S.load(od / "control.jsonl") if r["acc"] >= H.SOLVABLE and r["lang"] in H.LANGS]
        specs = [("timm", lg, "N") for lg in ok] if phase == "timm" else [("voynich", lg, L) for lg in ok for L in "AB"]
        run(phase, specs, workers, od, phase)
    report(od)

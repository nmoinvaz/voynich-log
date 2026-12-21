"""T381: decode attempt on text cleaned of the scribe's positional forms. T351's design (each common glyph group one letter, solved
with controls in 16 languages) is rerun with T351's seeds and settings on ZL text where line-final m is written back as r (T375, T377;
variant clean). Variant kt also merges t into k and cth into ckh (T378's free-variant candidate) and folds paragraph first lines'
display gallows into that class (p, f -> k; cph, cfh -> ckh), the Tiltman reading that T376's swap test could not separate. If those forms were the noise that kept the solver from reading the text,
the Voynich's share of its control's gain rises toward a decode; T351's plain run (results/t351) is the baseline.
Usage: t381_clean_decode.py REPO BIBLES WORK DL OUTDIR WORKERS control|voynich|report VARIANT [MOVES [RESTARTS]]   (VARIANT clean|kt)"""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402

GAL, KT, VARIANT, VARIANTS = {"p": "k", "f": "k", "cph": "ckh", "cfh": "ckh"}, {"t": "k", "cth": "ckh"}, None, ("clean", "kt")


def clean_words(words, start, variant):
    ws = [list(w) for w in words]
    if start and variant == "kt": ws = [[GAL.get(g, g) for g in w] for w in ws]
    if len(ws[-1]) >= 2 and ws[-1][-1] == "m": ws[-1][-1] = "r"
    if variant == "kt": ws = [[KT.get(g, g) for g in w] for w in ws]
    return [tuple(w) for w in ws]


def layout_pages(repo, layout):
    by = collections.defaultdict(list)
    for lg, page, words, start, _ in C.T.zl_lines(repo):
        if lg == layout and words: by[page] += clean_words(words, start, VARIANT)
    return list(by.values())


C.layout_pages = layout_pages


def init(args, moves, restarts, variant):
    global VARIANT
    VARIANT = variant; C.init(args, moves, restarts)


def run(specs, workers, path):
    done = set()
    if path.exists():
        for line in path.read_text().splitlines(): r = json.loads(line); done.add((r["kind"], r["merges"], r["lang"], r["layout"]))
    todo = [s for s in specs if tuple(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(C.ARGS, C.S.MOVES, C.S.RESTARTS, VARIANT)) as ex, open(path, "a") as f:
        for r in ex.map(C.job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['kind']} {r['merges']} {r['lang']} {r['layout']}: gain {r['gain']:+.4f}" + (f" acc {r['acc']:.3f}" if "acc" in r else ""), file=sys.stderr, flush=True)


def shares(od):
    ctl = {(r["merges"], r["lang"]): r for r in C.S.load(od / "control.jsonl")}
    vo = C.S.load(od / "voynich.jsonl") if (od / "voynich.jsonl").exists() else []
    sh = {(r["layout"], r["merges"], r["lang"]): r["gain"] / max(ctl[(r["merges"], r["lang"])]["gain"], 1e-9) for r in vo}
    return ctl, vo, sh


def decide(ctl, sh):
    nsolv = sum(r["acc"] >= C.SOLVABLE for r in ctl.values()); cand = []
    for (lay, m, lg), s in sh.items():
        if lg == "Arabic": continue
        rival = max((x for (l2, m2, g2), x in sh.items() if l2 == lay and m2 == m and g2 not in (lg, "Arabic")), default=float("-inf"))
        if s >= .5 and s - rival >= .2: cand.append((lay, m, lg, s, rival))
    return nsolv, cand


def report(base, t351):
    md = ["## T381: decode attempt on text cleaned of positional forms (ZL)\n",
          f"T351's glyph-chunk design, seeds and settings ({C.S.RESTARTS} restarts x {C.S.MOVES:,} moves, Rust solver). clean: line-final m -> r. "
          "kt: clean, t -> k and cth -> ckh, paragraph first lines p, f -> k and cph, cfh -> ckh. plain: T351's own results.\n",
          "### Controls: letters recovered (merges 100 / 200)\n", "| Language | plain | clean | kt |", "|---|---|---|---|"]
    runs = {"plain": shares(t351)}
    for v in VARIANTS:
        if (base / v / "control.jsonl").exists(): runs[v] = shares(base / v)
    for lg in C.S.LANGS:
        md.append(f"| {lg} | " + " | ".join(" / ".join(f"{runs[v][0][(m, lg)]['acc']:.0%}" if v in runs and (m, lg) in runs[v][0] else "–" for m in C.MERGES)
                                          for v in ("plain", "clean", "kt")) + " |")
    md += ["\n### Voynich: best share of the control's gain per layout (merges, language), Arabic shown apart\n",
           "| Run | A best | B best | Arabic best | Solvable controls |", "|---|---|---|---|---:|"]
    verdicts = {}
    for v, (ctl, vo, sh) in runs.items():
        best = lambda lay: max(((s, m, lg) for (l, m, lg), s in sh.items() if l == lay and lg != "Arabic"), default=None)
        ar = max(((s, l, m) for (l, m, lg), s in sh.items() if lg == "Arabic"), default=None); nsolv, cand = decide(ctl, sh)
        fmt = lambda b: f"{b[0]:.2f} ({b[1]}, {b[2]})" if b else "–"
        md.append(f"| {v} | {fmt(best('A'))} | {fmt(best('B'))} | {f'{ar[0]:.2f} ({ar[1]} {ar[2]})' if ar else '–'} | {nsolv} of {len(ctl)} |")
        verdicts[v] = (nsolv, cand, bool(vo))
    for v in VARIANTS:
        if v not in runs: continue
        top = sorted(((s, l, m, lg) for (l, m, lg), s in runs[v][2].items() if lg != "Arabic"), reverse=True)[:3]
        for s, l, m, lg in top:
            r = next(x for x in runs[v][1] if (x["layout"], x["merges"], x["lang"]) == (l, m, lg))
            md.append(f"- {v} {l} {m} {lg}: share {s:.2f}, decoded start `{r['real']['text'][:70]}`")
    done = [v for v in VARIANTS if v in verdicts and verdicts[v][2]]
    cands = [(v, c) for v in done for c in verdicts[v][1]]
    if not done: verdict = "pending: no Voynich phase run"
    elif any(verdicts[v][0] == 0 for v in done): verdict = "control-failed: a variant has no solvable control"
    elif cands: verdict = "candidate decode: " + "; ".join(f"{v} {l} {m} {lg} share {s:.2f} (next {r:.2f})" for v, (l, m, lg, s, r) in cands) + ". Inspect the text before any claim"
    elif all(verdicts[v][0] >= 8 for v in done): verdict = "refuted: cleaning does not let any non-Arabic language reach half its control's gain with a 0.2 lead"
    else: verdict = "undecided: fewer than 8 solvable controls in a variant"
    md += ["", "- Rule, fixed before the run: T351's rule per variant (candidate if a non-Arabic share >= 0.5 with a 0.2 lead over the next non-Arabic "
           "language in that layout and merges; refuted if none and >= 8 controls are solvable). Arabic is left out of the decision because T360 showed "
           "its share comes from its small control gain, not a reading. A candidate is a lead, not a decode, until independent starts agree (T360 method).",
           f"- Verdict: {verdict}\n"]
    (base / "t381.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, base, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    VARIANT = sys.argv[8]; assert VARIANT in VARIANTS + ("all",)
    C.S.MOVES = int(sys.argv[9]) if len(sys.argv) > 9 else C.S.MOVES
    C.S.RESTARTS = int(sys.argv[10]) if len(sys.argv) > 10 else 8
    C.ARGS = (repo, bib, dl); mx.setup(str(repo), str(dl))
    if phase == "report": report(base, Path(sys.argv[3]).resolve().parent / "results/t351")
    else:
        od = base / VARIANT; od.mkdir(parents=True, exist_ok=True)
        if phase == "control": run([("control", m, lg, "B") for m in C.MERGES for lg in C.S.LANGS], workers, od / "control.jsonl")
        elif phase == "voynich":
            ok = [(r["merges"], r["lang"]) for r in C.S.load(od / "control.jsonl") if r["acc"] >= C.SOLVABLE]
            run([("voynich", m, lg, L) for m, lg in ok for L in "AB"], workers, od / "voynich.jsonl")

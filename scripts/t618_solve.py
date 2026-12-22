"""T618: let each word type's split move inside the anneal, on our own cipher only. Plan: results/t618/plan.md.
Arms: L solves all words with mdl's unit inventory and a lattice of each word type's splits; La does the same over T610 arm a's sure words.
Imports T587's and T610's code and edits none of it.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001, set):
  t618_solve.py REPO BIBLES WORK DL OUTDIR WORKERS control|arms|report [MOVES [RESTARTS]]"""
import collections, hashlib, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_solve as T  # noqa: E402
import t610_solve as P  # noqa: E402
import data_graphs as G  # noqa: E402

S, bible_letters = C.S, C.bible_letters
TEXTS, SEEDS, ARMS = ("t580", "t535"), (0, 1, 2), ("L", "La")
NAME, ARM = T.NAME, {"L": "L", "La": "L+a"}
RATE, PROBE = 0.1, 4  # split-move share; restarts of the run that only times the lattice
FAVOR, REFUTE = .60, .149 + .05


def options(glyphs):
    """Every split of a glyph word: one whole unit, or a prefix and a suffix."""
    return [(("W", "".join(glyphs)),)] + [(("P", "".join(glyphs[:k])), ("S", "".join(glyphs[k:]))) for k in range(1, len(glyphs))]


def lattice(keys, splits, seq, tid, choose):
    """keys: the word type of each token; splits: its starting units; seq: the fit stream. Returns type per token and, per type, the candidates."""
    wid, cands, of, at = {}, [], [], 0
    for g, start in zip(keys, splits):
        ids = seq[at:at + len(start)]; at += len(start)
        if g not in wid:
            wid[g] = len(cands)
            alts = [o for o in options(g) if o != start and all(u in tid for u in o)] if choose and min(ids) >= 0 else []
            cands.append([(start, ids)] + [(o, [tid[u] for u in o]) for o in alts])
        assert cands[wid[g]][0] == (start, ids), "tokens of a word type must start alike"
        of.append(wid[g])
    return of, cands


def tail(of, cands):
    types = " ".join(f"{len(c)} " + " ".join(f"{len(ids)} " + " ".join(map(str, ids)) for _, ids in c) for c in cands)
    return f" lattice {RATE!r} {len(cands)} {types} {len(of)} " + " ".join(map(str, of))


class Tap:
    """Stands in for t347's subprocess module: appends the lattice to the solver input and keeps the raw stdout."""
    real, tail, seen = S.subprocess, "", []

    @classmethod
    def run(cls, cmd, **kw):
        out = cls.real.run(cmd, **{**kw, "input": kw["input"] + cls.tail})
        cls.seen.append((kw["input"], out.stdout))
        return out


def recompute(seq, key_ids, lm):
    """The score per full window of a stream under a key, from scratch."""
    a, order, x = lm.A, lm.order, [key_ids[t] if t >= 0 else None for t in seq]
    total = n = 0
    for i in range(order - 1, len(x)):
        w = x[i - order + 1:i + 1]
        if None in w: continue
        j = 0
        for c in w: j = j * a + c
        total += lm.lp[j]; n += 1
    return total / n


def prepare(text, arm, seed):
    tpages, truth = P.load_text(text, H.ARGS[0]); tw = [w for pg in tpages for w in pg]
    gwords = P.glyph_words(tpages)
    if arm == "La":
        main, sure = P.split_text(text, seed, gwords); flags = [g in sure[P.SURE] for g in gwords]
    else:
        main = H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}")); flags = [True] * len(gwords)
    words = [main[g] for g in gwords]
    seq, tid = P.fit_stream("a" if arm == "La" else "", words, flags)
    return tw, truth, gwords, words, flags, seq, tid


def solve(text, seed, seq, tid, of, cands, lm):
    """Returns the key per id, the candidate chosen per word type, the printed score and the seconds taken."""
    Tap.tail, Tap.seen = tail(of, cands), []; S.subprocess = Tap
    t0 = time.time()
    S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-{text}-mdl-{seed}"), False)
    secs = time.time() - t0
    (_, out), = Tap.seen; lines = out.split("\n")
    choice = [int(x) for x in lines[3].split()] or [0] * len(cands)
    return [int(x) for x in lines[1].split()], choice, float(lines[0]), secs


def final(of, cands, choice, seq, words):
    """The chosen split of each token and the stream it makes; a type with no choice keeps its starting ids."""
    picked = [cands[w][choice[w]] for w in of]
    return [u for u, _ in picked], [i for _, ids in picked for i in ids]


def job(spec):
    text, arm, seed = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, flags, seq, tid = prepare(text, arm, seed)
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    of, cands = lattice(gwords, words, seq, tid, True)
    K, choice, per, secs = solve(text, seed, seq, tid, of, cands, lm)
    end, ids = final(of, cands, choice, seq, words)
    key = {u: K[i] for u, i in tid.items()}
    got = P.score(end, tw, truth, key, ids, lm)
    same = lambda ws: sum(P.strings(w) == P.strings(t) for w, t in zip(ws, tw)) / len(tw)
    row = dict(text=text, arm=arm, seed=seed, acc=got["acc_all"], split_match=got["split_all"], split_start=same(words),
               moved=sum(a != b for a, b in zip(words, end)) / len(words), choice_tokens=sum(len(cands[w]) > 1 for w in of) / len(of),
               choice_types=sum(len(c) > 1 for c in cands), sure_tokens=sum(flags) / len(flags), units_start=len(seq), units_end=len(ids), units_true=len(truth),
               keyed=len(key), score=per, score_recomputed=recompute(ids, K, lm), seconds=secs, moves=S.MOVES, restarts=S.RESTARTS, order=lm.order, rate=RATE)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return row


class Three(Tap):
    """For the byte control: origin/main's binary and the new one on the same input, then the new one with the lattice."""
    base, outs, secs = None, {}, {}

    @classmethod
    def run(cls, cmd, **kw):
        body = kw["input"]
        for name, b, extra in (("main", cls.base, ""), ("new, option off", cmd[0], ""), ("new, one split per type", cmd[0], cls.tail)):
            t0 = time.time()
            out = cls.real.run([b], input=(body + extra).encode(), capture_output=True, check=True, env=kw.get("env")).stdout
            cls.outs[name], cls.secs[name] = out, time.time() - t0
        cls.seen.append((body, out.decode()))
        return cls.real.CompletedProcess(cmd, 0, out.decode(), "")


def control_job(spec):
    which, base, od = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    if which == "true":
        tw, truth, *_ = prepare("t580", "L", 0)
        seq, tid = P.fit_stream("", tw, [True] * len(tw))
        of, cands = lattice(tw, tw, seq, tid, False)  # a word type here is its true split
        Tap.tail, Tap.seen = tail(of, cands), []; S.subprocess = Tap
        r = T.job(("t580", "true", 0, None))
        return [dict(control="true splits through the lattice path, T580 seed 0", acc=r["acc"], bar=.98, passed=r["acc"] >= .98)]
    tw, truth, gwords, words, flags, seq, tid = prepare("t580", "L", 0)
    of, one = lattice(gwords, words, seq, tid, False)
    Three.base, Three.tail, Three.seen = base, tail(of, one), []; S.subprocess = Three
    r = T.job(("t580", "mdl", 0, "mdl"))
    (body, _), = Three.seen
    for name, out in Three.outs.items(): (Path(od) / f"control_mdl_s0.{name.split(',')[0]}{'_lattice' if 'split' in name else ''}.out").write_bytes(out)
    ids = body.split(); at = 13 + int(ids[1])
    assert [int(x) for x in ids[at:at + int(ids[12])]] == seq, "arm L's fit stream is not T587's mdl stream"
    stored = next(x for x in S.load(T.RES / "solve.jsonl") if (x["text"], x["arm"], x["seed"]) == ("t580", "mdl", 0))
    sha = {name: hashlib.sha256(out).hexdigest() for name, out in Three.outs.items()}
    rows = [dict(control=f"byte-identical stdout, {name} against main", stdout_bytes=len(out), sha256=sha[name], passed=out == Three.outs["main"])
            for name, out in Three.outs.items() if name != "main"]
    rows.append(dict(control="T587 mdl cell, T580 seed 0, through the lattice path", acc=r["acc"], t587=stored["acc"], passed=round(r["acc"], 3) == .126 and r["acc"] == stored["acc"]))
    # timing and bookkeeping of a lattice that does move, at a few restarts; its reading is not scored
    full, S.RESTARTS = S.RESTARTS, PROBE
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    of, cands = lattice(gwords, words, seq, tid, True)
    K, choice, per, secs = solve("t580", 0, seq, tid, of, cands, lm)
    _, end = final(of, cands, choice, seq, words)
    again = recompute(end, K, lm); S.RESTARTS = full; os.unlink(lm.lpf)
    ratio = secs / PROBE * full / Three.secs["main"]
    rows.append(dict(control=f"score recomputed from key and splits, lattice at {PROBE} restarts", score=per, recomputed=again,
                     types_moved=sum(c != 0 for c in choice), passed=abs(per - again) < 1e-8 and any(choice)))
    rows.append(dict(control="lattice time over main's, same cell (stop above 10)", main_seconds=Three.secs["main"], one_split_seconds=Three.secs["new, one split per type"],
                     lattice_seconds_scaled=secs / PROBE * full, ratio=ratio, passed=ratio <= 10))
    return rows


def graph(od, cells, posthoc):
    """cells: (column, text, seed, accuracy)."""
    x, y, w, h = 70, 62, 600, 300
    cols = ["mdl splits fixed (T587)", "L", "L+a", "true letters pinned"]
    svg = G.Svg(720)
    G.caption(svg, 16, 22, "T618: moving the splits inside the anneal reads no better", "one mark per seed; circles T580 B (decides), squares T535 B; the pinned state uses the truth and is post-hoc")
    xmap, ymap = G.axes(svg, x, y, w, h, (0.0, 4.0), (0.0, 1.0), "arm", "letters read right (share of all true letters)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    for bar, label in ((FAVOR, "favored at .60"), (REFUTE, "refuted at .199 and below")):
        svg.line(x, ymap(bar), x + w, ymap(bar), G.INK_SOFT)
        svg.text(x + 6, ymap(bar) - 5, label, size=11, fill=G.INK_SOFT)
    for i, col in enumerate(cols):
        svg.text(xmap(i + .5), y + h + 16, col, size=11, fill=G.INK, anchor="middle")
        color = G.SERIES[-1] if i == 0 else G.SERIES[2] if i == 3 else G.SERIES[0 if i == 1 else 1]
        for c, text, seed, acc in cells:
            if c == i:
                k = TEXTS.index(text)
                G.marker(svg, G.SHAPES[k], xmap(i + .34 + .32 * k + .07 * (seed - 1)), ymap(acc), color, f"{NAME[text]}, {col}, seed {seed}: {acc:.3f}")
    mid = lambda i: statistics.median(a for c, t, _, a in cells if (c, t) == (i, "t580"))
    G.callout(svg, xmap(1.34), ymap(mid(1)), f"blind median {mid(1):.3f}", dx=14, dy=-40)
    if posthoc: G.callout(svg, xmap(3.34), ymap(mid(3)), f"a state the anneal missed: {mid(3):.3f}", dx=-30, dy=-30)
    G.better_hint(svg, x, y, w, h, "right", label="better")
    height = G.footnote(svg, ["scripts/t618_solve.py, t618_check.py (solver/ lattice, 1M moves x 128 restarts, order 5)", "mdl splits fixed: results/t587"], G.host_specs(), [], y + h + 56,
                        "https://github.com/nmoinvaz/voynich-log")
    (od / "t618.svg").write_text(svg.finish(height))


def report(od):
    rows = S.load(od / "arms.jsonl"); ctl = json.loads((od / "control.json").read_text())
    stored = {(r["text"], r["seed"]): r["acc"] for r in S.load(T.RES / "solve.jsonl") if r["arm"] == "mdl"}
    posthoc = json.loads((od / "posthoc.json").read_text()) if (od / "posthoc.json").exists() else []
    pinned = [r for r in posthoc if r["restarts"] == PROBE]
    med = {(t, a): statistics.median(r["acc"] for r in rows if (r["text"], r["arm"]) == (t, a)) for t in TEXTS for a in ARMS}
    decide = [med["t580", a] for a in ARMS]
    verdict = "favored" if max(decide) >= FAVOR else "refuted" if max(decide) <= REFUTE else "undecided"
    md = ["# T618: each word type's split moving inside the anneal\n",
          f"{rows[0]['restarts']} restarts x {rows[0]['moves']:,} moves, order {rows[0]['order']}, split-move share {RATE}. Plan: plan.md.\n",
          f"## Verdict: {verdict}\n", "| Arm | T580 B median | Favored at | Refuted at or below |", "|---|---:|---:|---:|"]
    md += [f"| {ARM[a]} | {med['t580', a]:.3f} | {FAVOR:.3f} | {REFUTE:.3f} |" for a in ARMS]
    md += ["\nBaseline, not an arm: T587's runs with mdl's splits fixed read a median " + ", ".join(f"{statistics.median(stored[t, k] for k in SEEDS):.3f} on {NAME[t]}" for t in TEXTS) + ".",
           "\n![accuracy per arm](t618.svg)"]
    md += ["\n## Every cell\n", "Accuracy: letters right over all true letters; a letter counts only where its word's final split is the true one. Split match: share of word tokens split as the cipher did.\n",
           "| Text | Arm | Seed | Accuracy | Split match, start | Split match, end | Tokens moved | Units, end / true | Score | Seconds |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for t in TEXTS:
        for a in ARMS:
            for r in sorted((r for r in rows if (r["text"], r["arm"]) == (t, a)), key=lambda r: r["seed"]):
                md.append(f"| {NAME[t]} | {ARM[a]} | {r['seed']} | {r['acc']:.3f} | {r['split_start']:.3f} | {r['split_match']:.3f} | {r['moved']:.3f} | "
                          f"{r['units_end']} / {r['units_true']} | {r['score']:.4f} | {r['seconds']:.0f} |")
    md += ["\nThe split match at the start is mdl's. In L+a only the sure words can move.\n", "## Controls\n", "| Control | Result | Pass |", "|---|---|---|"]
    for c in ctl["controls"]:
        shown = ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v[:16] if isinstance(v, str) else v}" for k, v in c.items() if k not in ("control", "passed"))
        md.append(f"| {c['control']} | {shown} | {'yes' if c['passed'] else 'NO'} |")
    worst = max(abs(r["score"] - r["score_recomputed"]) for r in rows)
    md += [f"\nScore recomputed from the key and splits of all {len(rows)} arm solves: largest difference {worst:.1e}.\n",
           f"Binaries (sha256): main `{ctl['binaries']['main'][:16]}`, new `{ctl['binaries']['new'][:16]}`.\n"]
    if posthoc:
        md += ["## Post-hoc: did the anneal miss a better state?\n",
               "Not in the plan, decides nothing, uses the truth (scripts/t618_check.py). T580 B, the same lattice with every unit that has a true letter pinned to it, 4 restarts, against arm L's own state.",
               "The objective is the total the anneal maximizes; higher is better.\n",
               "| Seed | State | Units pinned | Accuracy | Split match | Words split in two that started whole | Objective |", "|---:|---|---:|---:|---:|---:|---:|"]
        md += [f"| {r['seed']} | {r['state']} | {r['pinned']} of {r['keyed']} | {r['acc']:.3f} | {r['split_match']:.3f} | {r['whole_to_two']} | {r['objective']:,.0f} |" for r in posthoc]
        gain = [b["objective"] - a["objective"] for a, b in zip(posthoc[::2], posthoc[1::2])]
        md += [f"\nThe pinned state outranks the blind one in {sum(g > 0 for g in gain)} of {len(gain)} seeds, by " + ", ".join(f"{g:,.0f}" for g in gain) + " nats.",
               "So the objective does not prefer the blind reading; the search never reaches the better one. It does not show that no wrong state scores higher still.\n"]
    (od / "t618.md").write_text("\n".join(md)); print("\n".join(md[:12]))
    cells = [(0, t, k, stored[t, k]) for t in TEXTS for k in SEEDS] + [(1 + ARMS.index(r["arm"]), r["text"], r["seed"], r["acc"]) for r in rows]
    graph(od, cells + [(3, "t580", r["seed"], r["acc"]) for r in pinned], posthoc)


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 1000000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "report":
        report(od); sys.exit(0)
    assert S.RUST, "set VOYNICH_ANNEAL"
    assert os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    base = S.RUST + ".main"
    sha = {n: hashlib.sha256(Path(p).read_bytes()).hexdigest() for n, p in (("new", S.RUST), ("main", base))}
    if phase == "control":
        rows = []
        with ProcessPoolExecutor(min(workers, 2), initializer=H.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
            for rs in ex.map(control_job, [(w, base, str(od)) for w in ("mdl", "true")]): rows += rs
        (od / "control.json").write_text(json.dumps(dict(binaries=sha, moves=S.MOVES, restarts=S.RESTARTS, controls=rows), indent=1) + "\n")
        for r in rows: print("pass" if r["passed"] else "FAIL", r)
        sys.exit(0 if all(r["passed"] for r in rows) else 3)
    ctl = json.loads((od / "control.json").read_text())
    assert all(r["passed"] for r in ctl["controls"]) and ctl["binaries"] == sha, "a control failed, or the binary changed since"
    path = od / "arms.jsonl"; done = {(r["text"], r["arm"], r["seed"]) for r in S.load(path)}
    todo = [s for s in [(t, a, k) for t in TEXTS for a in ARMS for k in SEEDS] if s not in done]
    with ProcessPoolExecutor(workers, initializer=H.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        futs = [ex.submit(job, s) for s in todo]
        for fut in as_completed(futs):
            r = fut.result(); f.write(json.dumps(r) + "\n"); f.flush()
            print(f"{r['text']} {r['arm']} seed {r['seed']}: acc {r['acc']:.3f} split {r['split_start']:.3f} -> {r['split_match']:.3f} {r['seconds']:.0f}s", file=sys.stderr, flush=True)

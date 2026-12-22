"""T597: let the letter model choose where our own cipher's words split. Plan: results/t597/plan.md.
Alternate between solving letters for the current splits and re-splitting every word type: whole, or one cut into a prefix and a suffix that
are both units of the current inventory, scored by the order-5 letter model over the neighbors' decoded letters plus the cost of writing each
unit given its letter. Reuses T587's adapter and T423's segmenter and parse; edits neither.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t597_loop.py REPO BIBLES WORK DL OUTDIR WORKERS control|main|report [MOVES [RESTARTS]]"""
import collections, json, math, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_adapter as A  # noqa: E402

S, bible_letters = C.S, C.bible_letters
HERE = Path(__file__).resolve().parent
T587 = HERE.parent / "results" / "t587"
MAXROUNDS, STOP_SHARE, ALPHA, SHOW = 8, .01, .5, 400
CONTROLS = (("ctl_true", "t580", "true", 0, .95), ("ctl_naibbe", "naibbe", "mdl", 0, .85))
MAIN = tuple((f"t580_mdl_s{s}", "t580", "mdl", s, None) for s in (0, 1, 2))
FAVORED, REFUTED = .60, .25
CEILING, DRIFT = .913, .02  # amendment.md: the type-level true start reads .913; the loop may move it by at most .02


def load_text(text, repo):
    """Pages of true unit words and the true letter per unit, as the earlier tasks read them."""
    if text == "t580": return A.convert(A.read(T587 / "t580_B_units.jsonl"))
    tpages, truth, _, _ = O.parse(repo)
    return tpages, truth


def start_splits(gwords, tw, start, seed, text, rnd_for):
    """word type -> units, tuple of (role, glyph string). Returns it and the rnd the first solve continues with."""
    if start == "true":
        by = collections.defaultdict(collections.Counter)
        for g, t in zip(gwords, tw): by[g][tuple(u[1] for u in t)] += 1
        def units(g, parts):
            s = "".join(g)
            return (("P", parts[0]), ("S", parts[1])) if len(parts) == 2 else (("W", s),)
        return {g: units(g, min(c, key=lambda u: (-c[u], len(u), u))) for g, c in by.items()}, rnd_for
    freq = collections.Counter(gwords)
    if text == "t580": seg_rnd, rnd = random.Random(f"587-t580-seg-mdl-{seed}"), rnd_for
    else: seg_rnd = rnd = random.Random(f"{H.SEED}-mdl-{seed}")
    an = H.seg_mdl(freq, seg_rnd)
    return {g: tuple(an[g]) for g in freq}, rnd


def stream(units):
    toks = [u for w in units for u in w]; c = collections.Counter(toks)
    tid = {t: i for i, t in enumerate(sorted((t for t in c if c[t] >= S.MINCOUNT), key=lambda t: (-c[t], t)))}
    return toks, [tid.get(t, -1) for t in toks], tid


def solve(units, lm, rnd):
    toks, seq, tid = stream(units)
    s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
    return s, {t: K[i] for t, i in tid.items()}, toks, seq


def score_round(gwords, tw, truth, cur, K, toks, seq, lm):
    """T587's accuracy: a letter counts only where its word's split equals the true split."""
    tt, it, match, bounds = [], iter(truth), 0, []
    for g, t in zip(gwords, tw):
        ys = [next(it) for _ in t]; bw = cur[g]; same = [u[1] for u in t] == [u[1] for u in bw]
        match += same; tt += ys if same else [None] * len(bw)
    L = [K[u] if u in K else -1 for u in toks]
    hit = sum(1 for x, y in zip(L, tt) if y is not None and x >= 0 and lm.al[x].translate(O.NORM) == y.translate(O.NORM))
    return dict(acc=hit / len(truth), split_match=match / len(gwords), known=sum(t >= 0 for t in seq) / len(seq), units=len(set(toks)), keyed=len(K),
                solved="".join(lm.al[x] if x >= 0 else "." for x in L[:SHOW]), true="".join(y if y is not None and len(y) == 1 else "." for y in tt[:SHOW]))


def resplit(gwords, cur, K, lm, rnd, trace=None):
    """One sweep: every word type, in random order, takes the candidate the current key reads best. Returns new splits and the number changed."""
    A_, n, lp = lm.A, getattr(lm, "order", 3) - 1, lm.lp
    pos = collections.defaultdict(list)
    for p, g in enumerate(gwords): pos[g].append(p)
    inv, K = set(K), dict(K)
    dec = [[K.get(u, -1) for u in cur[g]] for g in gwords]
    nu, nl, hl = collections.Counter(), collections.Counter(), collections.Counter(K.values())
    for g, ps in pos.items():
        for u in cur[g]:
            nu[u] += len(ps)
            if u in K: nl[K[u]] += len(ps)
    order = sorted(pos); rnd.shuffle(order); new, changed = dict(cur), 0
    N = len(gwords); V = len({x for g in gwords for x in g}); lex = lambda u: (len(u[1]) + 1) * math.log(V + 1) + math.log(2)

    def left(p):
        out, q = [], p - 1
        while q >= 0 and len(out) < n: out = dec[q] + out; q -= 1
        return ([-1] * n + out)[-n:]

    def right(p):
        out, q = [], p + 1
        while q < N and len(out) < n: out = out + dec[q]; q += 1
        return (out + [-1] * n)[:n]

    def lm_sum(ctxs, cl):
        tot = 0.0
        for lf, rt in ctxs:
            seq = lf + cl + rt
            for i in range(n, len(seq)):
                z = seq[i]
                if z < 0: continue
                idx = 0
                for x in seq[i - n:i]:
                    if x < 0: break
                    idx = idx * A_ + x
                else: tot += lp[idx * A_ + z]
        return tot

    def unit_cost(units, letters, f):
        extra, tot = collections.Counter(), 0.0
        for u, l in zip(units, letters):
            m = nl[l] + extra[l] + ALPHA * (hl[l] + 1); a = nu[u] + ALPHA
            tot += math.lgamma(a + f) - math.lgamma(a) - math.lgamma(m + f) + math.lgamma(m); extra[l] += f
        return tot

    for g in order:
        ps = pos[g]; f = len(ps); now = cur[g]
        for u in now:
            nu[u] -= f
            if K.get(u, -1) >= 0: nl[K[u]] -= f
        s = "".join(g); ctxs = [(left(p), right(p)) for p in ps]; cands = [(("W", s),)]
        for k in range(1, len(g)):
            pu, su = ("P", "".join(g[:k])), ("S", "".join(g[k:]))
            if pu in inv and su in inv: cands.append((pu, su))
        best = None
        for c in cands:
            if all(u in K for u in c): letters = [K[u] for u in c]; sc = lm_sum(ctxs, letters) + unit_cost(c, letters, f)
            else:
                sc, l = max((lm_sum(ctxs, [l]) + unit_cost(c, [l], f), l) for l in range(A_)); letters = [l]; sc -= lex(c[0])
            if trace is not None: trace.append((g, f, c, c == now, letters, round(sc, 1), round(lm_sum(ctxs, letters), 1)))
            key = (sc, c == now, len(c) == 1)
            if best is None or key > best[0]: best = (key, c, letters)
        _, c, letters = best
        for u, l in zip(c, letters):
            K.setdefault(u, l); nu[u] += f; nl[l] += f
        for p in ps: dec[p] = list(letters)
        if c != now: new[g] = c; changed += 1
    return new, changed


def run_one(spec):
    run, text, start, seed, bar = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    tpages, truth = load_text(text, repo); lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    tw = [w for pg in tpages for w in pg]; gwords = [tuple(H.G.findall("".join(u[1] for u in w))) for w in tw]
    first = random.Random(f"587-t580-{'true' if start == 'true' else 'mdl'}-{seed}")
    cur, rnd = start_splits(gwords, tw, start, seed, text, first)
    for r in range(MAXROUNDS + 1):
        t0 = time.time()
        if r:
            cur, changed = resplit(gwords, cur, K, lm, random.Random(f"597-{run}-order-r{r}")); rnd = random.Random(f"597-{run}-r{r}")
        else: changed = None
        t1 = time.time(); s, K, toks, seq = solve([cur[g] for g in gwords], lm, rnd)
        row = dict(run=run, text=text, start=start, seed=seed, round=r, resplit=changed, word_types=len(cur), score=s,
                   secs_resplit=round(t1 - t0, 1), secs_solve=round(time.time() - t1, 1), **score_round(gwords, tw, truth, cur, K, toks, seq, lm))
        ruled = changed is not None and changed <= STOP_SHARE * len(cur)
        row["final"] = ruled or r == MAXROUNDS; row["stop"] = "rule" if ruled else "cap" if r == MAXROUNDS else None
        yield row
        if row["final"]: break
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)


def job(spec):
    path = Path(spec[-1]); spec = spec[:-1]; out = []
    for row in run_one(spec):
        with open(path, "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"{row['run']} r{row['round']}: acc {row['acc']:.3f} split {row['split_match']:.3f} resplit {row['resplit']} types {row['word_types']}"
              f" solve {row['secs_solve']}s resplit {row['secs_resplit']}s{' FINAL ' + row['stop'] if row['final'] else ''}", file=sys.stderr, flush=True)
        out = row
    return out


def init(args, moves, restarts):
    H.init(args, moves, restarts)


def rows_of(path):
    """Last attempt of every (run, round)."""
    by = {}
    for r in S.load(path): by[r["run"], r["round"]] = r
    return by


def finals(path):
    by = rows_of(path); runs = {}
    for (run, rd), r in sorted(by.items()):
        runs.setdefault(run, []).append(r)
    return {k: v for k, v in runs.items() if v[-1]["final"]}


def phase(specs, workers, od, name):
    path = od / f"{name}.jsonl"; done = set(finals(path)) if path.exists() else set()
    for run in done: print(f"{run} already final", file=sys.stderr)
    todo = [s + (str(path),) for s in specs if s[0] not in done]
    if path.exists() and todo:  # drop partial rows of unfinished runs
        keep = [l for l in path.read_text().splitlines() if json.loads(l)["run"] in done]; path.write_text("".join(l + "\n" for l in keep))
    with ProcessPoolExecutor(workers, initializer=init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
        futs = [ex.submit(job, s) for s in todo]
        for fut in as_completed(futs): fut.result()


def control_verdict(od, amended=False):
    fin = finals(od / "control.jsonl"); ok = True; lines = []
    for run, text, start, seed, bar in CONTROLS:
        rs = fin.get(run)
        if not rs: ok = False; lines.append(f"{run}: missing"); continue
        last = rs[-1]
        if amended and start == "true":
            drift = last["acc"] - rs[0]["acc"]; good = abs(drift) <= DRIFT and last["stop"] == "rule"
            lines.append(f"{run}: final accuracy {last['acc']:.3f}, drift from round 0 {drift:+.3f} (bound {DRIFT}), stop {last['stop']}: {'pass' if good else 'FAIL'} (amended)")
        else:
            good = last["acc"] >= bar and last["stop"] == "rule"
            lines.append(f"{run}: final accuracy {last['acc']:.3f} (bar {bar:.2f}), stop {last['stop']} at round {last['round']}: {'pass' if good else 'FAIL'}")
        ok &= good
    return ok, lines


def table(rs):
    rows = ["| Round | Types re-split | Split match | Accuracy | Word types | Units keyed |", "|---:|---:|---:|---:|---:|---:|"]
    for r in rs: rows.append(f"| {r['round']} | {'-' if r['resplit'] is None else r['resplit']} | {r['split_match']:.3f} | {r['acc']:.3f} | {r['word_types']} | {r['keyed']} |")
    return rows


def report(od):
    md = ["# T597: can the letter model choose where our own cipher's words split?\n",
          f"Solver: T347 Rust, {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, letter model order {S.ORDER}, Latin Bible model, init noise {os.environ.get('VOYNICH_INIT_NOISE')}.",
          "Loop: solve, re-split every word type, solve again; stop when a round re-splits at most 1% of the word types, or at round 8. Plan: `plan.md`.\n",
          "Accuracy: letters right in correctly split words over all true letters. Split match: word tokens split as the cipher did.\n"]
    cp = od / "control.jsonl"
    if cp.exists():
        ok, lines = control_verdict(od); fin = finals(cp)
        md += ["## Controls\n", "| Control | Final accuracy | Bar | Stop | Round | Verdict |", "|---|---:|---:|---|---:|---|"]
        for run, text, start, seed, bar in CONTROLS:
            if run in fin: l = fin[run][-1]; md.append(f"| {run} ({text}, {start} start) | {l['acc']:.3f} | {bar:.2f} | {l['stop']} | {l['round']} | {'pass' if l['acc'] >= bar and l['stop'] == 'rule' else 'FAIL'} |")
        for run, *_ in CONTROLS:
            if run in fin: md += [f"\n### {run}\n"] + table(fin[run])
        md += ["\nAmended control (`amendment.md`, decided after seeing the true-start result; the main run is exploratory):\n"] + [f"- {l}" for l in control_verdict(od, amended=True)[1]] + [""]
    mp = od / "main.jsonl"
    if mp.exists():
        fin = finals(mp); md += ["## Main run: T580 B seed 900, mdl start\n", "### Every seed and round\n", "| Seed | Round | Types re-split | Split match | Accuracy |", "|---:|---:|---:|---:|---:|"]
        for run in sorted(fin):
            for r in fin[run]: md.append(f"| {r['seed']} | {r['round']} | {'-' if r['resplit'] is None else r['resplit']} | {r['split_match']:.3f} | {r['acc']:.3f} |")
        last = {k: v[-1] for k, v in fin.items()}; first = {k: v[0] for k, v in fin.items()}
        md += ["\n### Medians over seeds\n", "| Quantity | Median |", "|---|---:|", f"| Round 0 split match | {statistics.median(r['split_match'] for r in first.values()):.3f} |",
               f"| Round 0 accuracy | {statistics.median(r['acc'] for r in first.values()):.3f} |", f"| Final split match | {statistics.median(r['split_match'] for r in last.values()):.3f} |",
               f"| Final accuracy | {statistics.median(r['acc'] for r in last.values()):.3f} |", f"| Final round | {statistics.median(r['round'] for r in last.values()):g} |"]
        old = {r["seed"]: r for r in S.load(T587 / "solve.jsonl") if r["text"] == "t580" and r["arm"] == "mdl"}
        md += ["\n### Round 0 against T587's mdl arm (same splits and random streams)\n", "| Seed | Round 0 accuracy | T587 accuracy | Round 0 split match | T587 split match |", "|---:|---:|---:|---:|---:|"]
        for run in sorted(first): k = first[run]["seed"]; md.append(f"| {k} | {first[run]['acc']:.3f} | {old[k]['acc']:.3f} | {first[run]['split_match']:.3f} | {old[k]['split_match']:.3f} |")
        rounds = max(len(v) for v in fin.values())
        md += ["\n| Round | Median split match | Median accuracy | Seeds still running the loop |", "|---:|---:|---:|---:|"]
        for i in range(rounds):
            rs = [v[i] for v in fin.values() if len(v) > i]
            md.append(f"| {i} | {statistics.median(r['split_match'] for r in rs):.3f} | {statistics.median(r['acc'] for r in rs):.3f} | {len(rs)} |")
        med = statistics.median(r["acc"] for r in last.values())
        verdict = "Favored" if med >= FAVORED else "Refuted" if med <= REFUTED else "Undecided"
        md += ["\n## Verdict (the rule fixed in plan.md)\n", "| Verdict | Condition |", "|---|---|", f"| Favored | median final accuracy >= {FAVORED:.2f} |",
               f"| Refuted | median final accuracy <= {REFUTED:.2f} |", "| Undecided | otherwise |", f"\nT580 median final accuracy {med:.3f} over {len(last)} seeds. Verdict under the registered rule: **{verdict}**, exploratory (control amended after seeing it; see `amendment.md`).\n",
               f"Each seed's final accuracy as a share of the type-level ceiling {CEILING}: " + ", ".join(f"seed {r['seed']} {r['acc']:.3f} = {r['acc'] / CEILING:.0%}" for r in sorted(last.values(), key=lambda r: r["seed"])) + f"; median {med:.3f} = {med / CEILING:.0%}.\n",
               f"## First {SHOW} solved letters of the best and worst runs\n"]
        for label, run in (("best", max(last, key=lambda k: last[k]["acc"])), ("worst", min(last, key=lambda k: last[k]["acc"]))):
            r = last[run]
            md += [f"### {label}: seed {r['seed']}, round {r['round']}, accuracy {r['acc']:.3f}\n", "Solved (`.` unknown):", f"```\n{r['solved']}\n```",
                   "True letters at the same positions (`.` where the split differs):", f"```\n{r['true']}\n```"]
    (od / "t597.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, ph = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 1000000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    if ph == "control":
        phase(CONTROLS, workers, od, "control"); ok, lines = control_verdict(od); print("\n".join(lines)); sys.exit(0 if ok else 3)
    elif ph == "main":
        ok, lines = control_verdict(od, amended=True)
        if not ok: print("stop: a control failed\n" + "\n".join(lines), file=sys.stderr); sys.exit(3)
        phase(MAIN, workers, od, "main")
    else: report(od)

"""T363: religious cribs where a scribe put them. Model: the T362 square table (blind split, 40 parts per side, two-side solver, order 4).
A crib's letters are forced onto consecutive tokens at a place (running pairing); the rest of the key is solved. A true crib at its true
place should give a higher solved score than the same crib at 30 decoy paragraph starts (or ends, for closings): z = (score - decoy mean)
/ decoy sd. Placements where a symbol would need two letters more than once are inconsistent and count as misses.
Controls: Latin, Italian and German Bible text coded with the B layout's own parts, the language's invocation planted at the start,
re-split blindly; the true crib and the same letters scrambled are tested at token 0.
Voynich: opening cribs at the first paragraph of each section (by the transcription's section code) and of the layout; closing cribs at
the end of each section's last paragraph. Key-free screen: a page-head invocation in a fixed code would put one word type at the head of
many pages.
Usage: t363_cribs.py REPO BIBLES WORK DL OUTDIR WORKERS [screen|control|voynich|report] [MOVES [RESTARTS]]"""
import collections, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402
from t346_decode import bible_letters, clean  # noqa: E402

S = Q.S
CRIBS = {"In nomine Domini amen": ("Latin", "open"), "In nomine Patris et Filii et Spiritus Sancti amen": ("Latin", "open"),
         "Incipit liber": ("Latin", "open"), "Al nome di Dio amen": ("Italian", "open"), "In nome di Dio amen": ("Italian", "open"),
         "In gottes namen amen": ("German", "open"), "Deo gratias amen": ("Latin", "close"), "Explicit": ("Latin", "close")}
PLANT = {"Latin": "In nomine Domini amen", "Italian": "Al nome di Dio amen", "German": "In gottes namen amen"}
NDECOY, SEEDS, ZBAR_CTL, ZBAR_V, SEED, ARGS, CACHE = 30, (1, 2, 3), 3.0, 3.5, 363, None, {}


def letters(phrase): return "".join(clean(w) for w in phrase.split())


def scrambled(s, seed):
    r = random.Random(f"{SEED}-scramble-{seed}"); x = list(s)
    while "".join(x) == s: r.shuffle(x)
    return "".join(x)


def lm_for(lang):
    if lang not in CACHE:
        repo, bib, dl = ARGS; text = bible_letters(bib, lang, "tail"); lm = S.NLM(text, Q.ORDER); pc = collections.Counter(zip(text, text[1:]))
        lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]; CACHE[lang] = lm
    return CACHE[lang]


def text_for(kind, lang, key):
    """kind control: key = seed, Bible coded with the invocation planted at the start; kind voynich: key = layout. Returns
    (units, toks, unit start token, unit end token, truth letters or None)."""
    ck = (kind, lang if kind == "control" else None, key)
    if ck not in CACHE:
        repo, bib, dl = ARGS; units = Q.layout_units(repo, "B" if kind == "control" else key); truth = None
        if kind == "control":
            lm = lm_for(lang); rnd = random.Random(f"{SEED}-{lang}-{key}"); _, rows, cols, _, cp, cs = Q.symbols(units)
            tab = Q.code_table(lm, rows, cols, cp, cs, rnd); plain = letters(PLANT[lang]) + bible_letters(bib, lang, "head")[key * 20000:]
            units, truth, _ = Q.coded(units, plain, lm, tab, rnd, False)
        sp, rows, cols, _, _, _ = Q.symbols(units); toks, starts, ends = [], [], []
        rid, cid = {p: i for i, p in enumerate(rows)}, {s: Q.K + i for i, s in enumerate(cols)}
        for u in units:
            starts.append(len(toks))
            for l in u["lines"]:
                for w in l: p, s = sp[w]; toks += [rid.get(p, -1)] + ([cid.get(s, -1)] if s else [])
            ends.append(len(toks))
        CACHE[ck] = (units, toks, starts, ends, truth)
    return CACHE[ck]


def fix(toks, at, lets, lm):
    """Force lets onto toks[at:]; returns the fixed dict and the number of tokens whose symbol already had another letter."""
    ix = {c: i for i, c in enumerate(lm.al)}; fx, conflicts = {}, 0; at = max(at, 0)
    for t, c in zip(toks[at:at + len(lets)], lets):
        if t < 0 or c not in ix: continue
        if fx.get(t, ix[c]) != ix[c]: conflicts += 1; continue
        fx[t] = ix[c]
    return fx, conflicts


def job(spec):
    """spec: (phase, lang, key, crib, variant, at, role, label). role: test or decoy."""
    phase, lang, key, crib, variant, at, role, label = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl))
    lm = lm_for(lang); units, toks, _, _, truth = text_for(phase, lang, key)
    lets = letters(crib) if variant != "scrambled" else scrambled(letters(crib), key); fx, conf = fix(toks, at, lets, lm)
    out = dict(phase=phase, lang=lang, key=key, crib=crib, variant=variant, at=at, role=role, label=label, conflicts=conf, nfixed=len(fx))
    if conf > 1: return dict(out, score=None)
    rnd = random.Random(f"{SEED}-{phase}-{lang}-{key}-{crib}-{variant}-{at}")
    s, K, _ = S.solve(toks, [-1] * len(toks), lm, rnd, False, None, fx, Q.SIDES); out["score"] = s
    if role == "test": out["text"] = "".join(lm.al[K[t]] if t >= 0 else "." for t in toks[at:at + 60])
    return out


def init(args, moves, restarts):
    global ARGS
    ARGS = args; S.init(args, moves, restarts)


def run(specs, workers, path):
    key = lambda r: (r["phase"], r["lang"], r["key"], r["crib"], r["variant"], r["at"])
    done = {key(r) for r in S.load(path)}; todo = [s for s in specs if s[:6] not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo, chunksize=4):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            if r["role"] == "test": print(f"{r['phase']} {r['lang']} {r['key']} {r['crib']} {r['variant']} @{r['label']}: {r['score']}", file=sys.stderr, flush=True)


def decoys(starts, ends, exclude, kind, n, seed):
    pool = [i for i in range(len(starts)) if i not in exclude and ends[i] - starts[i] >= 10]
    pick = random.Random(f"{SEED}-decoys-{seed}").sample(pool, min(n, len(pool)))
    return [(starts[i] if kind == "open" else ends[i], i) for i in pick]


def control_specs():
    specs = []
    for lang, crib in PLANT.items():
        for g in SEEDS:
            units, toks, starts, ends, _ = text_for("control", lang, g)
            for variant in ("true", "scrambled"):
                specs.append(("control", lang, g, crib, variant, 0, "test", "start"))
                specs += [("control", lang, g, crib, variant, a, "decoy", f"u{i}") for a, i in decoys(starts, ends, {0}, "open", NDECOY, f"{lang}{g}")]
    return specs


def places(units, starts, ends):
    """Openings: the first unit of the layout and of each section; closings: the last unit of each section, end-aligned later."""
    first, last = {}, {}
    for i, u in enumerate(units): first.setdefault(u["sec"], i); last[u["sec"]] = i
    op = sorted(set(first.values()) | {0}); cl = sorted(set(last.values()))
    return op, cl


def voynich_specs():
    specs = []
    for layout in "AB":
        units, toks, starts, ends, _ = text_for("voynich", None, layout); op, cl = places(units, starts, ends)
        for crib, (lang, kind) in CRIBS.items():
            n = len(letters(crib)); at = lambda i: starts[i] if kind == "open" else ends[i] - n
            for i in (op if kind == "open" else cl): specs.append(("voynich", lang, layout, crib, "true", at(i), "test", f"{units[i]['page']} {units[i]['sec']}"))
            specs += [("voynich", lang, layout, crib, "true", (a if kind == "open" else a - n), "decoy", f"u{i}")
                      for a, i in decoys(starts, ends, set(op if kind == "open" else cl), kind, NDECOY, f"{layout}{crib}")]
    return specs


def zscores(rows):
    g = collections.defaultdict(lambda: dict(test=[], decoy=[]))
    for r in rows: g[(r["phase"], r["lang"], r["key"], r["crib"], r["variant"])][r["role"]].append(r)
    out = []
    for k, d in g.items():
        ds = [r["score"] for r in d["decoy"] if r["score"] is not None]
        m, s = (statistics.mean(ds), statistics.stdev(ds)) if len(ds) > 2 else (float("nan"), float("nan"))
        for r in d["test"]: out.append(dict(r, z=(r["score"] - m) / s if r["score"] is not None and s > 0 else None, ndecoy=len(ds), decoy_mean=m))
    return out


def screen(repo):
    """Page heads: the most common first word of a page, and the most common first row part, as shares of pages."""
    md = ["### Key-free screen: one invocation at the head of every page\n", "| Layout | Pages | Top page-first word (share) | Top first row part (share) | Top line-first word on other lines (share) |", "|---|---:|---|---|---|"]
    verdict = []
    for layout in "AB":
        units = Q.layout_units(repo, layout); sp = Q.symbols(units)[0]; heads, seen, other = [], set(), []
        for u in units:
            ws = [w for l in u["lines"] for w in l]
            if not ws: continue
            if u["page"] not in seen: seen.add(u["page"]); heads.append(ws[0])
            other += [l[0] for l in u["lines"][1:] if l]
        hw, hn = collections.Counter(heads).most_common(1)[0]; hp, pn = collections.Counter(sp[w][0] for w in heads).most_common(1)[0]
        ow, on = collections.Counter(other).most_common(1)[0]
        md.append(f"| {layout} | {len(heads)} | `{''.join(hw)}` ({hn / len(heads):.0%}) | `{''.join(hp)}` ({pn / len(heads):.0%}) | `{''.join(ow)}` ({on / len(other):.0%}) |")
        verdict.append(f"{layout} {'refuted' if hn / len(heads) < .10 else 'consistent' if hn / len(heads) >= .25 else 'undecided'}")
    md += ["", "- Rule, fixed before the run: a page-head invocation in a fixed code puts one word type at the head of >= 25% of pages; "
           f"refuted if the top page-first word heads < 10% of pages. Verdict: {', '.join(verdict)}\n"]
    return md


def report(repo, od):
    md = ["## T363: religious cribs where a scribe put them\n",
          f"Model: T362 square table (blind split, {Q.K} parts per side, two-side solver, order {Q.ORDER}), {S.RESTARTS} restarts x {S.MOVES:,} moves per solve. "
          f"A crib's letters are forced onto consecutive tokens; z = (solved score - mean of {NDECOY} decoy places) / their sd. Placements needing "
          "two letters for one symbol more than once are inconsistent and count as misses.\n"] + screen(repo)
    ctl = zscores(S.load(od / "control.jsonl")); det = lambda v: sum(1 for r in ctl if r["variant"] == v and r["z"] is not None and r["z"] >= ZBAR_CTL)
    nt, ns = sum(r["variant"] == "true" for r in ctl), sum(r["variant"] == "scrambled" for r in ctl)
    md += ["### Controls: the invocation planted at the start of coded Bible text\n", "| Language | Seed | Crib | z true | z scrambled |", "|---|---:|---|---:|---:|"]
    by = {(r["lang"], r["key"], r["variant"]): r for r in ctl}
    for lang, crib in PLANT.items():
        for g in SEEDS:
            f = lambda v: (lambda r: "inconsistent" if r and r["score"] is None else f"{r['z']:.2f}" if r and r["z"] is not None else "")(by.get((lang, g, v)))
            md.append(f"| {lang} | {g} | {crib} | {f('true')} | {f('scrambled')} |")
    ok = nt == 9 and det("true") >= 7 and det("scrambled") <= 1
    md.append(f"\n- Controls: true crib detected {det('true')}/{nt}, scrambled false alarms {det('scrambled')}/{ns} (z >= {ZBAR_CTL}) -> {'pass' if ok else 'FAIL'}\n")
    vo = zscores(S.load(od / "voynich.jsonl"))
    if vo:
        md += ["### Voynich\n", "| Layout | Crib | Place | Fixed symbols | z | Decoded at the place |", "|---|---|---|---:|---:|---|"]
        for r in sorted(vo, key=lambda r: -(r["z"] if r["z"] is not None else -99)):
            zs = "inconsistent" if r["score"] is None else f"{r['z']:.2f}"
            md.append(f"| {r['key']} | {r['crib']} | {r['label']} | {r['nfixed']} | {zs} | `{r.get('text', '')[:40]}` |")
        hits = [r for r in vo if r["z"] is not None and r["z"] >= ZBAR_V]
        verdict = "control-failed" if not ok else (f"candidate: {len(hits)} crib place(s) at z >= {ZBAR_V}; inspect before any claim" if hits else "refuted: no crib stands out at its place")
    else: verdict = "control-failed: the Voynich phase does not run" if (ctl and not ok) else "pending"
    md += ["", f"- Rule, fixed before the run: controls pass if the true crib reaches z >= {ZBAR_CTL} in >= 7 of 9 and the scrambled crib in <= 1 of 9; "
           f"the Voynich runs only then; candidate if any crib place reaches z >= {ZBAR_V} (stricter for the number of places tested), else refuted.",
           f"- Verdict: {verdict}\n"]
    (od / "t363.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 2
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "screen": print("\n".join(screen(repo)))
    elif phase == "control": run(control_specs(), workers, od / "control.jsonl"); report(repo, od)
    elif phase == "voynich":
        ctl = zscores(S.load(od / "control.jsonl"))
        ok = sum(r["variant"] == "true" for r in ctl) == 9 and sum(1 for r in ctl if r["variant"] == "true" and r["z"] is not None and r["z"] >= ZBAR_CTL) >= 7 \
            and sum(1 for r in ctl if r["variant"] == "scrambled" and r["z"] is not None and r["z"] >= ZBAR_CTL) <= 1
        if ok: run(voynich_specs(), workers, od / "voynich.jsonl")
        report(repo, od)
    else: report(repo, od)

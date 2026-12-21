"""T485: readable stroke-count variants inside the word on T466's chosen cipher. Plan: results/t485/plan.md.
Usage: t485_inside.py REPO BIBLES WORK DL OUTDIR"""
import itertools, json, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t466_unfitted as U  # noqa: E402

CHART, Q, M, SEEDS = "r2", .5, .25, range(1, 6)
VS = [0, .1, .25, .5, .75, 1.0]
N, T448, SC = U.N, U.T448, U.SC
INNER = {}


def run_changes(w):
    """w with one run of e or of i one stroke longer or shorter, runs staying within 1 to 3."""
    out, i = [], 0
    for g, run in itertools.groupby(w):
        n = len(list(run))
        if g in ("e", "i"): out += [w[:i] + (g,) * k + w[i + n:] for k in (n - 1, n + 1) if 1 <= k <= 3]
        i += n
    return out


def stroke_readings(w):
    """Readings of w after one stroke more or fewer, alone or with a closing glyph put back."""
    out = set()
    for x in run_changes(w):
        r = U.parse("".join(x))
        if r is not None: out.add(r)
        if x[-1] in U.F: out.update(U.restorations(x))
    return out


def reading(w):
    r = U.parse("".join(w))
    if r is not None: return r
    c = U.restorations(w) if w[-1] in U.F else []
    if c: return c[0] if len(c) == 1 else None
    c = stroke_readings(w)
    return c.pop() if len(c) == 1 else None


def readable(w):
    if w not in INNER:
        r = reading(w)
        INNER[w] = [x for x in run_changes(w) if U.parse("".join(x)) is None
                    and not (x[-1] in U.F and U.restorations(x)) and stroke_readings(x) == {r}]
    return INNER[w]


class Inside(U.Modifying):
    v, checked = 0, True

    def __init__(self, chart, q, seed=None):
        U.Modifying.__init__(self, chart, q, seed)
        self.inner = random.Random(f"inside {N.SEED if seed is None else seed}")

    def word(self, unit, last):
        s = super().word(unit, last)
        if not self.v or self.inner.random() >= self.v: return s
        w = N.glyphs(s); c = readable(w) if self.checked else run_changes(w)
        return "".join(self.inner.choice(c)) if c else s


def text(L, v, seed=None, q=Q, checked=True):
    Inside.v, Inside.checked = v, checked
    return U.run("Latin", L, CHART, q, M, seed=seed)


def dump(T): return "".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in N.flat(T))


def recovered(T):
    good = tot = 0
    for w, u in zip(SC.words(T), U.UNITS["Latin"]):
        r = reading(w)
        good += sum(a == b for a, b in zip(r, u)) if r is not None and len(r) == len(u) else 0; tot += len(u)
    return good / tot


def grid(job):
    L, v, checked = job; T = text(L, v, checked=checked); ws = SC.words(T)
    out = {**N.gate(T), "recovered": recovered(T), "unaware": U.read(T, U.UNITS["Latin"]),
           "changed": sum(U.parse("".join(w)) is None and not (w[-1] in U.F and U.restorations(w)) for w in ws) / len(ws)}
    if v == 0 and checked:
        out["capacity"] = sum(bool(readable(w)) for w in ws) / len(ws)
        out["has_run"] = sum(bool(run_changes(w)) for w in ws) / len(ws)
        out["identical"] = dump(T) == (U.OUT.parent / f"t466/r2_q050_m025_latin_{L}.lines.jsonl").read_text()
    return job, out


def measured(T, L):
    r = T448.measures(T, T448.SEED); V = T448.measures(U.V[L], T448.SEED)
    return {"gate": N.gate(T), "recovered": recovered(T), "near": r["near"], "missed": T448.misses(r, V), "v_near": V["near"]}


def seeded(job):
    v, q, seed = job; T = text("B", v, seed=seed, q=q)
    if v and q == Q: (U.OUT / f"r2_q050_m025_v{int(v * 100):03d}_seed{seed:02d}_latin_B.lines.jsonl").write_text(dump(T))
    return job, measured(T, "B")


def chosen_a(v):
    T = text("A", v)
    if v: (U.OUT / f"r2_q050_m025_v{int(v * 100):03d}_latin_A.lines.jsonl").write_text(dump(T))
    return measured(T, "A")


def premise(L):
    lines = N.flat(U.V[L])
    cut = [[tuple(g for i, g in enumerate(w) if not (i and g in ("e", "i") and w[i - 1] == g)) for w in ln] for ln in lines]
    return {n: (N.gates.singleton_share(x), N.gates.h2(N.chars(x)), N.gates.h2(x)) for n, x in (("as written", lines), ("runs cut to one", cut))}


def med(rows):
    g = {k: statistics.median(x["gate"][k] for x in rows) for k in rows[0]["gate"]}
    return g, statistics.median(x["near"] for x in rows), statistics.median(len(x["missed"]) for x in rows)


if __name__ == "__main__":
    U.setup(); N.Scribe = Inside; U.INIT = Inside.__init__
    pool = multiprocessing.get_context("fork").Pool(2)

    # controls
    res = dict(pool.map(grid, [(L, v, True) for L in "AB" for v in VS], 1))
    ok = all(res[L, 0, True]["identical"] for L in "AB") and all(x["recovered"] >= .99 for x in res.values())
    md = ["## T485 controls", "", "### 1. v = 0 against T466 r2_q050_m025 texts",
          "", f"Byte-identical: A {res['A', 0, True]['identical']}, B {res['B', 0, True]['identical']}",
          "", "### 2. Decryption with the key", "", "| v | A | B | A, stroke rule unknown | B, stroke rule unknown | Words with a stroke change A | B |",
          "|---:|" + "---:|" * 6]
    md += [f"| {v:g} | " + " | ".join(f"{res[L, v, True][k]:.2%}" for k in ("recovered", "unaware", "changed") for L in "AB") + " |" for v in VS]
    md += ["", "Tables' capacity (v = 0 text):", "", "| Layout | Words with an e or i run | Words with a readable change |", "|---|---:|---:|"]
    md += [f"| {L} | {res[L, 0, True]['has_run']:.1%} | {res[L, 0, True]['capacity']:.1%} |" for L in "AB"]
    md += ["", f"Controls pass: {ok}"]
    (U.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok: sys.exit("control-failed: nothing further scored")

    # selection on A
    VG = {L: N.gate(U.V[L]) for L in "AB"}; t = VG["A"]
    ceil = dict(pool.map(grid, [("A", v, False) for v in VS[1:]], 1))
    h2ok = [v for v in VS[1:] if N.passes(res["A", v, True], t)["h2"]]
    best = min(h2ok, key=lambda v: (abs(res["A", v, True]["single"] - t["single"]), v)) if h2ok else VS[1]
    reach = [v for v in h2ok if abs(res["A", v, True]["single"] - t["single"]) <= .10 * t["single"]]
    md = ["## T485: stroke-count variants", "", "✓ / ✗ = passes the gate against the Voynich of that layout."]
    for L in "AB":
        md += ["", f"### Layout {L}, seed 461", "", f"| v | {N.HEAD} | Passed |", "|---:|" + "---:|" * 6, f"| Voynich {L} | {N.row(VG[L])} | - |"]
        md += [f"| {v:g}{' (chosen)' if v == best and L == 'A' else ''} | {N.row(res[L, v, True], VG[L])} | {sum(N.passes(res[L, v, True], VG[L]).values())} |" for v in VS]
    md += ["", "### Ceiling, A: no readability check", "", f"| v | {N.HEAD} | Recovered | Words changed |", "|---:|" + "---:|" * 7]
    md += [f"| {v:g} | {N.row(x, t)} | {x['recovered']:.1%} | {x['changed']:.1%} |" for (_, v, _), x in ceil.items()]

    # B, held out
    qs = [Q]
    t484 = U.OUT.parent / "t484/t484.json"
    qb = json.load(open(t484))["fit"]["B"]
    if qb != Q: qs.append(qb)
    S = dict(pool.map(seeded, [(v, q, s) for q in qs for v in (0, best) for s in SEEDS], 1))
    A = {v: chosen_a(v) for v in (0, best)}
    md += ["", "### Seed 461 on A, T448", "", "| v | Near-repeat excess | Traits missed (of 12) | Traits |", "|---:|---:|---:|---|",
           f"| Voynich A | {A[0]['v_near']:+.1%} | - | |"]
    md += [f"| {v:g} | {x['near']:+.1%} | {len(x['missed'])} | {', '.join(x['missed'])} |" for v, x in A.items()]
    M_ = {}
    for q in qs:
        md += ["", f"### B, seeds 1 to 5, q = {q:g}" + ("" if q == Q else " (T484's q, descriptive)"), "",
               f"| v | Seed | {N.HEAD} | Near-repeat excess | T448 missed | Traits |", "|---:|---:|" + "---:|" * 7 + "---|",
               f"| Voynich B | - | {N.row(VG['B'])} | {S[0, q, 1]['v_near']:+.1%} | - | |"]
        for v in (0, best):
            R = [S[v, q, s] for s in SEEDS]; M_[v, q] = med(R)
            md += [f"| {v:g} | {s} | {N.row(x['gate'], VG['B'])} | {x['near']:+.1%} | {len(x['missed'])} | {', '.join(x['missed'])} |" for s, x in zip(SEEDS, R)]
            g, near, miss = M_[v, q]
            md.append(f"| {v:g} | median | {N.row(g, VG['B'])} | {near:+.1%} | {miss} | |")

    P = {L: premise(L) for L in "AB"}
    md += ["", "### Premise check: the Voynich with e and i runs cut to one stroke", "", "| Layout | Text | Singletons | h2 chars / glyphs |", "|---|---|---:|---:|"]
    md += [f"| {L} | {n} | {x[0]:.1%} | {x[1]:.3f} / {x[2]:.3f} |" for L in "AB" for n, x in P[L].items()]

    g, _, miss = M_[best, Q]; base = M_[0, Q][2]; vb = VG["B"]
    single = abs(g["single"] - vb["single"]) <= .10 * vb["single"]; h2 = N.passes(g, vb)["h2"]
    dec = all(x["recovered"] >= .99 for x in S.values())
    if not dec: verdict = "control-failed"
    elif not reach: verdict = "refuted"
    elif single and h2 and miss <= base: verdict = "favored"
    else: verdict = "undecided"
    md += ["", "## Verdict", "", f"- v > 0 with h2 passing on A: {h2ok or 'none'}; of those with singletons within 10%: {reach or 'none'}",
           f"- chosen v: {best:g}; B singletons {g['single']:.1%} against {vb['single']:.1%} (within 10%: {single}); h2 passes: {h2}",
           f"- median traits missed on B: {miss} against {base} at v = 0", f"- decryption at all B seeds >= 99%: {dec}", f"- Verdict: {verdict}"]
    (U.OUT / "t485.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    json.dump({"voynich": VG, "grid": {f"{L}|{v:g}": res[L, v, True] for L in "AB" for v in VS},
               "ceiling": {f"{v:g}": x for (_, v, _), x in ceil.items()}, "chosen": best,
               "seeds": [{"v": v, "q": q, "seed": s, **x} for (v, q, s), x in S.items()], "A": {f"{v:g}": x for v, x in A.items()},
               "premise": P, "verdict": verdict}, open(U.OUT / "t485.json", "w"), indent=1)

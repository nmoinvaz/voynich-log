"""T488: repeat screen with a types gate and banded two-sided tests. Plan: results/t488/plan.md.
Usage: t488_repeat_bands.py REPO BIBLES SCRIPTS DL OUTDIR gate|control|screen [SHARD NSHARDS]"""
import itertools, json, math, sys
from pathlib import Path
here = Path(sys.argv[3]); args = sys.argv[1:]
bib, dl, out, mode = Path(args[1]), Path(args[3]), Path(args[4]), args[5]
shard, nshards = (int(args[6]), int(args[7])) if len(args) > 6 else (0, 1)
sys.path.insert(0, str(here))
sys.argv = [sys.argv[0], args[0], str(bib), str(here), str(dl), str(out), mode]
import t471_repeat_habit as t  # noqa: E402
rs = t.rs

BANDS = {"lag 1": (1,), "lags 2-4": (2, 3, 4), "lags 5-10": (5, 6, 7, 8, 9, 10)}
SCHEMES = t.SCHEMES
GRID = [(1, 0, 0)] + list(itertools.product((2, 4, 8, 16, 32, 64, 128), (.3, .6, .8, .95), (2, 5, 10, 20)))
PLANT = t.PLANT
TOLS = (.05, .10, .15, .20, .25, .30, .40, .50, .60, .80, 1.0)
LANGS = ("Latin", "Arabic", "Tagalog")


def bands(words):
    r = dict(zip(t.LAGS, rs.ratios(words, t.LAGS)))
    # expected pairs at lag k are proportional to 300 - k
    return [sum(r[k] * (rs.PAGE - k) for k in ks) / sum(rs.PAGE - k for k in ks) for ks in BANDS.values()]


def within(types, a, b):
    return abs(types / a - 1) <= .25 and abs(types / b - 1) <= .25


def loss(m, a):
    return sum(math.log(max(x, .01) / max(y, .01)) ** 2 for x, y in zip(m, a))


def devs(m, b):
    return [abs(math.log(max(x, .01) / max(y, .01))) for x, y in zip(m, b)]


def voynich():
    return {L: (bands(u), t.types10k(u), len(u)) for L, u in rs.voynich_by_language().items()}


def pairs():
    for i, path in enumerate(sorted(bib.glob("*.xml"))):
        if i % nshards != shard:
            continue
        for scheme, units in rs.schemes(rs.bible_words(path)).items():
            if len(units) >= 5 * rs.PAGE:
                yield path.stem, scheme, units


def gate():
    vy = voynich(); a, b = vy["A"][1], vy["B"][1]
    with open(out / f"gate_{shard}.tsv", "w") as f:
        for lang, scheme, units in pairs():
            if len(units) < 10000:
                f.write(f"{lang}\t{scheme}\t{len(units)}\t\t\t\n"); continue
            first, lo, hi = None, None, None
            for g in GRID:  # ascending k, stop at the first pass
                n = t.types10k(t.respell(units, *g))
                lo, hi = min(lo or n, n), max(hi or n, n)
                if within(n, a, b):
                    first = g[0]; break
            f.write(f"{lang}\t{scheme}\t{len(units)}\t{'none' if first is None else first}\t{lo:.0f}\t{hi:.0f}\n")
            f.flush()


def candidate(units, lo, hi):
    """Lag bands and types at every grid point that can pass the gate for some target in ta, tb."""
    res = {}
    for g in GRID:
        w = t.respell(units, *g); n = t.types10k(w)
        if n and lo <= n <= hi:
            res[g] = (bands(w), n)
    return res


def judge(cand, a, b):
    """Fit on a = (bands, types), report the deviations from b."""
    ok = [g for g, (_, n) in cand.items() if within(n, a[1], b[1])]
    if not ok:
        return {"gate": False}
    g = min(ok, key=lambda g: loss(cand[g][0], a[0]))
    m, n = cand[g]
    return {"gate": True, "point": g, "bands": m, "types": n, "dev": devs(m, b[0]), "types_ok": abs(n / b[1] - 1) <= .25}


def survives(r, tol):
    return r["gate"] and r["types_ok"] and all(d <= x for d, x in zip(r["dev"], tol))


def control():
    vy = voynich(); na, nb = vy["A"][2], vy["B"][2]
    res = {}
    for lang in LANGS:
        limit, rs.LIMIT = rs.LIMIT, 10 ** 7
        words = rs.bible_words(bib / f"{lang}.xml")
        rs.LIMIT = limit
        g = [x for w in words[limit:] for x in rs.graphemes(w)]
        units = ["".join(g[j:j + 2]) for j in range(0, len(g) - 1, 2)]
        assert len(units) >= 20 * (na + nb), (lang, len(units))
        targets = []
        for i in range(20):
            planted = t.respell(units[i * (na + nb):(i + 1) * (na + nb)], *PLANT, seed=100 + i)
            targets.append(((bands(planted[:na]), t.types10k(planted[:na])),
                            (bands(planted[na:]), t.types10k(planted[na:]))))
            if i == 0:
                with open(out / f"planted_{lang}.lines.jsonl", "w") as f:
                    text = [["u%d" % x] for x in planted]
                    for j in range(0, len(text), 10):
                        f.write(json.dumps(text[j:j + 10]) + "\n")
        types = [x[1] for ab in targets for x in ab]
        cands = {s: candidate(u, .75 * min(types), 1.25 * max(types))
                 for s, u in rs.schemes(words[:4 * limit]).items()}
        reps = [{"a": a, "b": b, **{s: judge(cands[s], a, b) for s in SCHEMES},
                 "true settings": judge({PLANT: cands["chunk 2"][PLANT]}, a, b)} for a, b in targets]
        res[lang] = reps
        print(lang, len(units), "units", flush=True)
    count = {}
    for tol in itertools.product(TOLS, repeat=3):
        count[tol] = {L: {s: sum(survives(x[s], tol) for x in res[L]) for s in SCHEMES} for L in LANGS}

    def margin(c):
        return min(min(n["chunk 2"] - 16, 4 - max(v for s, v in n.items() if s != "chunk 2")) for n in c.values())

    best = max(count, key=lambda tol: (margin(count[tol]), -sum(tol)))
    ok = margin(count[best]) >= 0
    json.dump({"passed": ok, "tol": best, "margin": margin(count[best]), "voynich": vy, **res},
              open(out / "control.json", "w"))
    q = [tol for tol in count if margin(count[tol]) >= 0]
    print(f"\n{len(q)} of {len(count)} tolerance triples qualify; chosen {best}, margin {margin(count[best])}")
    print("\nSurvivals in 20 replicates at the chosen tolerances (gate = replicates with a gate-passing point)")
    print("| language | scheme | gate | survives | median dev lag 1 | lags 2-4 | lags 5-10 |\n|---|---|---:|---:|---:|---:|---:|")
    for L in LANGS:
        for s in SCHEMES + ("true settings",):
            r = [x[s] for x in res[L]]
            d = [x["dev"] for x in r if x["gate"]]
            med = " | ".join(f"{sorted(v)[len(v) // 2]:.2f}" for v in zip(*d)) if d else "- | - | -"
            print(f"| {L} | {s} | {sum(x['gate'] for x in r)} | {sum(survives(x, best) for x in r)} | {med} |")
    print("\nControl", "PASSED" if ok else "FAILED")


def screen():
    c = json.load(open(out / "control.json"))
    assert c["passed"], "control failed: no screen"
    vy = voynich(); a, b = vy["A"][:2], vy["B"][:2]
    with open(out / f"gate_all.tsv") as f:
        keep = {tuple(x.split("\t")[:2]) for x in f if x.split("\t")[3] not in ("", "none")}
    with open(out / f"screen_{shard}.tsv", "w") as f:
        for lang, scheme, units in pairs():
            if (lang, scheme) not in keep:
                continue
            r = judge(candidate(units, .75 * max(a[1], b[1]), 1.25 * min(a[1], b[1])), a, b)
            f.write(f"{lang}\t{scheme}\t{json.dumps(r)}\t{survives(r, c['tol'])}\n"); f.flush()


if __name__ == "__main__":
    {"gate": gate, "control": control, "screen": screen}[mode]()

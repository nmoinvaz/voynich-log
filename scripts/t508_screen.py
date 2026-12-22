"""T508: repeat screen with a frequency-rank spectrum of short-range repeats. Plan: results/t508/plan.md.
Usage: t508_screen.py REPO BIBLES SCRIPTS DL OUTDIR WORKERS plant|control|screen"""
import itertools, json, math, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
sys.dont_write_bytecode = True
orig = sys.argv[:]
mode, workers = orig[7], int(orig[6])
sys.path.insert(0, orig[3])
sys.argv = orig[:6] + ["gate"]
import t488_repeat_bands as b  # noqa: E402
sys.argv = orig
t, rs = b.t, b.rs
bib, out, dl = b.bib, b.out, b.dl

PAGE, SHORT, FLOOR, EXP_MIN = rs.PAGE, 10, .01, 5
LANGS, SCHEMES = b.LANGS, b.SCHEMES
VARIANTS = ("bands", "type", "mass")
TOLS = (.05, .075, .10, .125, .15, .20, .25, .30, .35, .40, .50, .60, .80, 1.0)
PLANT_GRID = list(itertools.product((2, 4, 8, 16), (.05, .10, .20, .30, .40, .60), (2, 5, 10, 20)))
PLANT_TARGET = (1.245, 1.425, 1.245)
PLANT_WINDOWS = (20, 21, 22)
GRID = b.GRID + [g for g in itertools.product((2, 4, 8, 16, 32, 64, 128), (.05, .10, .20, .40), (2, 5, 10, 20))]
PRIMARY = "type"


@lru_cache(maxsize=None)
def expected_per_type(n, c):
    """Expected short-range repeats of a type seen c times on a page of n words, in a random order of the page."""
    tot = 0.0
    for j in range(n):
        m = min(SHORT, j); q = 1.0
        for i in range(m):
            q *= (n - c - i) / (n - 1 - i)
        tot += 1 - q
    return c * tot / n


def share_ratios(obs, exp):
    so, se = sum(obs), sum(exp)
    return [[(o / e) / (so / se) if e > 0 and so else None, e] for o, e in zip(obs, exp)]


def spectrum(words):
    """Two decile cuts of the text's word types by frequency rank: ten equal groups of types ("type"), and ten
    groups of equal token mass ("mass"). Each decile's share of short-range repeats over its share under a
    within-page shuffle, with the shuffle's expected repeat count beside it."""
    pages = [words[i:i + PAGE] for i in range(0, len(words) - PAGE + 1, PAGE)]
    freq = Counter(w for p in pages for w in p)
    order = sorted(freq, key=lambda w: -freq[w])
    total = sum(freq.values())
    td = {w: r * 10 // len(order) for r, w in enumerate(order)}
    md, cum = {}, 0
    for w in order:
        md[w] = cum * 10 // total; cum += freq[w]
    obs_t, exp_t, obs_m, exp_m = [0.0] * 10, [0.0] * 10, [0.0] * 10, [0.0] * 10
    for p in pages:
        for j, w in enumerate(p):
            if j and w in p[max(0, j - SHORT):j]:
                obs_t[td[w]] += 1; obs_m[md[w]] += 1
        for w, c in Counter(p).items():
            e = expected_per_type(len(p), c); exp_t[td[w]] += e; exp_m[md[w]] += e
    return {"type": share_ratios(obs_t, exp_t), "mass": share_ratios(obs_m, exp_m)}


def stats(words):
    return {"bands": b.bands(words), **spectrum(words)}


def pairs(m, v, variant):
    """(model, target) pairs the variant tests: the three bands, then each decile with at least EXP_MIN
    expected repeats in both texts."""
    out_ = list(zip(m["bands"], v["bands"]))
    if variant != "bands":
        out_ += [(x[0], y[0]) for x, y in zip(m[variant], v[variant])
                 if x[0] is not None and y[0] is not None and x[1] >= EXP_MIN and y[1] >= EXP_MIN]
    return out_


def lg(x, y):
    return math.log(max(x, FLOOR) / max(y, FLOOR))


def loss(m, a, variant):
    return sum(lg(x, y) ** 2 for x, y in pairs(m, a, variant))


def maxdev(m, v, variant):
    return max(abs(lg(x, y)) for x, y in pairs(m, v, variant))


def voynich():
    return {L: {"stats": stats(u), "types": t.types10k(u), "n": len(u)} for L, u in rs.voynich_by_language().items()}


def judge(cand, a, b_):
    """cand {grid point: (stats, types)}; a, b_ {"stats", "types"}. Fit each variant on a, report the deviation from b_."""
    ok = [g for g, (_, n) in cand.items() if b.within(n, a["types"], b_["types"])]
    if not ok:
        return {"gate": False}
    r = {"gate": True}
    for v in VARIANTS:
        g = min(ok, key=lambda g: loss(cand[g][0], a["stats"], v))
        r[v] = {"point": g, "types": cand[g][1], "maxdev": maxdev(cand[g][0], b_["stats"], v),
                "tested": len(pairs(cand[g][0], b_["stats"], v))}
    return r


def survives(r, variant, tol):
    return r["gate"] and r[variant]["maxdev"] <= tol


def lang_units(lang):
    limit, rs.LIMIT = rs.LIMIT, 10 ** 7
    words = rs.bible_words(bib / f"{lang}.xml")
    rs.LIMIT = limit
    g = [x for w in words[limit:] for x in rs.graphemes(w)]
    return words, limit, ["".join(g[j:j + 2]) for j in range(0, len(g) - 1, 2)]


def plant_one(lang):
    vy = voynich(); na, nb = vy["A"]["n"], vy["B"]["n"]
    _, _, units = lang_units(lang)
    assert len(units) >= (PLANT_WINDOWS[-1] + 1) * (na + nb), (lang, len(units))
    segs = [units[w * (na + nb):(w + 1) * (na + nb)] for w in PLANT_WINDOWS]
    rows = []
    for g in PLANT_GRID:
        bs = [b.bands(t.respell(s, *g, seed=100 + i)[na:]) for i, s in enumerate(segs)]
        m = [sum(x) / len(x) for x in zip(*bs)]
        rows.append((max(abs(math.log(x / y)) for x, y in zip(m, PLANT_TARGET)), g, m))
    rows.sort()
    return lang, rows


def plant():
    with ProcessPoolExecutor(min(workers, 3)) as ex:
        res = dict(ex.map(plant_one, LANGS))
    chosen, md = {}, ["# T508 plant selection\n", f"Target bands {PLANT_TARGET}; windows {PLANT_WINDOWS}; closest by max |log(band / target)|.\n"]
    for lang in LANGS:
        rows = res[lang]; chosen[lang] = list(rows[0][1])
        inr = sum(all(1.2 <= x <= 1.5 for x in m) for _, _, m in rows)
        md += [f"\n## {lang}: {inr} of {len(rows)} grid points have all three bands in 1.2-1.5; chosen {tuple(rows[0][1])}\n",
               "| k | p | W | lag 1 | lags 2-4 | lags 5-10 | max abs log dev |\n|---:|---:|---:|---:|---:|---:|---:|"]
        md += [f"| {g[0]} | {g[1]} | {g[2]} | {m[0]:.2f} | {m[1]:.2f} | {m[2]:.2f} | {d:.3f} |" for d, g, m in rows[:8]]
    json.dump(chosen, open(out / "plant.json", "w"))
    (out / "plant.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


def targets(lang, plant_pt):
    vy = voynich(); na, nb = vy["A"]["n"], vy["B"]["n"]
    _, _, units = lang_units(lang)
    assert len(units) >= 20 * (na + nb)
    res = []
    for i in range(20):
        w = t.respell(units[i * (na + nb):(i + 1) * (na + nb)], *plant_pt, seed=100 + i)
        res.append(({"stats": stats(w[:na]), "types": t.types10k(w[:na]), "n": na},
                    {"stats": stats(w[na:]), "types": t.types10k(w[na:]), "n": nb}))
        if i == 0:
            with open(out / f"planted_{lang}.lines.jsonl", "w") as f:
                text = [["u%d" % x] for x in w]
                for j in range(0, len(text), 10):
                    f.write(json.dumps(text[j:j + 10]) + "\n")
    return res


def cand_slice(lang, scheme, lo, hi, grid):
    words, limit, _ = lang_units(lang)
    units = rs.schemes(words[:4 * limit])[scheme]
    res = {}
    for g in grid:
        w = t.respell(units, *g); n = t.types10k(w)
        if n and lo <= n <= hi:
            res[g] = (stats(w), n)
    return lang, scheme, res


def cand_job(a):
    return cand_slice(*a)


def control():
    plant_pts = {L: tuple(v) for L, v in json.load(open(out / "plant.json")).items()}
    vy = voynich(); res, jobs = {}, []
    with ProcessPoolExecutor(workers) as ex:
        tg = dict(zip(LANGS, ex.map(targets, LANGS, [plant_pts[L] for L in LANGS])))
        for L in LANGS:
            ty = [x["types"] for ab in tg[L] for x in ab]
            lo, hi = .75 * min(ty), 1.25 * max(ty)
            for s in SCHEMES:
                for i in range(8):
                    jobs.append((L, s, lo, hi, GRID[i::8]))
        cands = {}
        for lang, s, part in ex.map(cand_job, jobs):
            cands.setdefault((lang, s), {}).update(part)
            print(lang, s, len(part), flush=True)
    for L in LANGS:
        res[L] = [{s: judge(cands[(L, s)], a, b_) for s in SCHEMES} | {"true settings": judge({plant_pts[L]: cands[(L, "chunk 2")][plant_pts[L]]}, a, b_)
                  if plant_pts[L] in cands[(L, "chunk 2")] else {"gate": False}} for a, b_ in tg[L]]
    count = {v: {tol: {L: {s: sum(survives(x[s], v, tol) for x in res[L]) for s in SCHEMES + ("true settings",)} for L in LANGS}
                 for tol in TOLS} for v in VARIANTS}

    def margin(c):
        return min(min(n["chunk 2"] - 16, 4 - max(x for s, x in n.items() if s not in ("chunk 2", "true settings"))) for n in c.values())

    verdict = {}
    md = ["# T508 control: weak planted habit, calibration on A, judged on B\n",
          f"Plant per language (k, p, W): {plant_pts}. 20 replicates. Survivals in 20.\n",
          "Voynich: " + json.dumps({L: {"bands": [round(x, 2) for x in vy[L]['stats']['bands']], "type deciles": [[round(r, 2) if r else None, round(e)] for r, e in vy[L]['stats']['type']],
                                     "types": vy[L]['types']} for L in ("A", "B")}) + "\n"]
    for v in VARIANTS:
        best = max(TOLS, key=lambda tol: (margin(count[v][tol]), -tol))
        q = [tol for tol in TOLS if margin(count[v][tol]) >= 0]
        verdict[v] = {"passed": bool(q), "tol": best, "margin": margin(count[v][best]), "qualifying": q}
        md.append(f"\n## Statistic: {v}{' (decides)' if v == PRIMARY else ' (reference)' if v == 'bands' else ' (exploratory)'}; "
                  f"{len(q)} of {len(TOLS)} tolerances qualify; closest {best}, margin {margin(count[v][best])}\n")
        for L in LANGS:
            md += [f"\n{L}\n", "| tol | true chunk 2 | true settings | word | letter | chunk 1-2 | chunk 3 |\n|---:|---:|---:|---:|---:|---:|---:|"]
            for tol in TOLS:
                c = count[v][tol][L]
                md.append(f"| {tol} | {c['chunk 2']} | {c['true settings']} | {c['word']} | {c['letter']} | {c['chunk 1-2']} | {c['chunk 3']} |")
    ok = verdict[PRIMARY]["passed"]
    md.append(f"\nControl {'PASSED' if ok else 'FAILED'} on the deciding statistic ({PRIMARY}).")
    (out / "control.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    json.dump({"verdict": verdict, "plant": plant_pts, "voynich": vy, "targets": tg, "results": res}, open(out / "control.json", "w"))


def screen_job(a):
    lang, scheme, lo, hi, va, vb = a
    _, scheme, cand = cand_slice(lang, scheme, lo, hi, GRID)
    return lang, scheme, judge(cand, va, vb)


def screen():
    c = json.load(open(out / "control.json"))
    v = c["verdict"][PRIMARY]
    assert v["passed"], "control failed: no screen"
    va, vb = c["voynich"]["A"], c["voynich"]["B"]
    lo, hi = .75 * max(va["types"], vb["types"]), 1.25 * min(va["types"], vb["types"])
    keep = [x.split("\t")[:2] for x in open(Path(__file__).resolve().parent.parent / "results/t488/gate_all.tsv").read().splitlines()[1:]
            if x.split("\t")[3] not in ("", "none")]
    print(len(keep), "gate-passing pairs", flush=True)
    done = 0
    with ProcessPoolExecutor(workers) as ex, open(out / "screen.tsv", "w") as f:
        for lang, scheme, r in ex.map(screen_job, [(L, s, lo, hi, va, vb) for L, s in keep]):
            f.write(f"{lang}\t{scheme}\t{json.dumps(r)}\t{survives(r, PRIMARY, v['tol'])}\n"); f.flush()
            done += 1
            if done % 20 == 0:
                print(done, "pairs", flush=True)


if __name__ == "__main__":
    {"plant": plant, "control": control, "screen": screen}[mode]()

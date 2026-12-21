"""T394: vowels one glyph each, consonants not one-to-one (a fast scribe's table). Two forms:
H: each consonant may have several glyphs (homophones, chosen at random each time); M: several consonants share one glyph (merged into
k groups at random). Vowels are each language's Sukhotin vowels on its own plain text; glyphs are the 28 commonest Voynich units.
Part 1, entropy. h2 = conditional entropy of a glyph given the previous one, word boundaries as a symbol (T350's h2). Ten European
languages, plain, H, and M at k = 4..16 and at K_V, the Voynich's own count of consonant-like units (Sukhotin's split on ZL, units with
>= 0.2% of glyphs), 3 random partitions each (median). Voynich: ZL and IT2a, A and B, all words.
Rule, fixed before running: merged consonants "can reach" the Voynich's h2 if some language's median h2 at k = K_V is <= the highest
Voynich cell + 0.1 bits; "cannot" if every language's is > the highest Voynich cell + 0.3; otherwise undecided. H is reported.
Part 2, language. T392's profile (top 200 types as CV templates, JSD) with T392's languages, references and Voynich variants; the
control keys are H and M (k = K_V) instead of a homophonic key on every letter. Per model and mode, the control passes if coded
held-out halves rank their own language first in >= 70% and top 3 in >= 90%. Per layout and variant: "match L" if ZL and IT2a both rank
L first with JSD <= the smallest q95 and margin >= the largest median margin of the passing models; "no language matches" if both
best JSDs exceed the largest own-language max; control-failed if no model passes that mode; otherwise undecided.
Usage: t394_vowels_fixed.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t350_chunk_premise import h2  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402
from t392_cv_language import HALF, SKIP, VARIANTS, alphabetic, norm, profile, rank  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
NATURAL = ["Latin", "Italian", "German", "French", "Spanish", "Czech", "Polish", "Hungarian", "Finnish", "Turkish"]
KS, NPART, SEED = (4, 6, 8, 10, 12, 14, 16), 3, 394


def key_h(V, words, units, rnd):
    f = collections.Counter(c for w in words for c in w); u = units[:]; rnd.shuffle(u)
    vs = [c for c, _ in f.most_common() if c in V]; cs = [c for c, _ in f.most_common() if c not in V]
    g = {c: [u[i]] for i, c in enumerate(vs)}; rest = u[len(vs):]
    for i, c in enumerate(cs): g[c] = [rest[i % len(rest)]]
    for i, x in enumerate(rest[len(cs):]): g[cs[i % len(cs)]].append(x)
    return g


def key_m(V, words, units, k, rnd):
    f = collections.Counter(c for w in words for c in w); u = units[:]; rnd.shuffle(u)
    vs = [c for c in f if c in V]; cs = [c for c in f if c not in V]; rnd.shuffle(cs); k = min(k, len(cs))
    g = {c: [u[i]] for i, c in enumerate(vs)}; rest = u[len(vs):]
    for i, c in enumerate(cs): g[c] = [rest[i if i < k else rnd.randrange(k)]]
    return g


def enc(words, g, rnd):
    return [tuple(rnd.choice(g[c]) for c in w) for w in words]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    langs = {}
    for f in sorted(bib.glob("*.xml")):
        if f.stem.endswith("-tok") or f.stem in SKIP: continue
        ws = [w for w in (norm(x) for x in bible_u(bib, f.stem)) if w]
        if len(ws) >= 2 * HALF and alphabetic(ws): langs[f.stem] = ws
    vy, allz = {}, []
    for k, fl in FILES.items():
        L = lines(repo / fl)
        for lg in "AB":
            vy[(k, lg, "raw")] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
            vy[(k, lg, "midline")] = vy[(k, lg, "core")] = [tuple(w) for l in L if l[0] == lg for w in l[2][1:-1]]
            if k == "ZL": allz += vy[(k, lg, "raw")]
    units = [g for g, _ in collections.Counter(g for w in allz for g in w).most_common(28)]
    VV = sukhotin(allz); gc = collections.Counter(g for w in allz for g in w); n = sum(gc.values())
    cons_v = sorted((g for g, c in gc.items() if g not in VV and c / n >= .002), key=lambda g: -gc[g]); KV = len(cons_v)
    md = ["## T394: vowels one glyph each, consonants not one-to-one\n",
          f"Voynich (ZL, Sukhotin): vowel-like {' '.join(sorted(VV))}; consonant-like units with >= 0.2% of glyphs: {KV} ({' '.join(cons_v)}).\n",
          "### Part 1: conditional glyph entropy h2 (bits)\n"]
    vh = {f"{k} {lg}": h2(vy[(k, lg, 'raw')]) for k in FILES for lg in "AB"}; vmax = max(vh.values())
    md += ["| Voynich | h2 |", "|---|---:|"] + [f"| {c} | {v:.3f} |" for c, v in vh.items()]
    ks = sorted(set(KS) | {KV})
    md += ["", "| Language | Vowels | Consonants | Plain | H | " + " | ".join(f"M k={k}" for k in ks) + " |", "|---|---|---:|---:|---:|" + "---:|" * len(ks)]
    atkv = {}
    for lg in NATURAL:
        ws = langs[lg][:HALF]; V = sukhotin(ws); nc = len({c for w in ws for c in w} - V)
        hh = h2(enc(ws, key_h(V, ws, units, rnd), rnd)); row = []
        for k in ks:
            m = statistics.median(h2(enc(ws, key_m(V, ws, units, k, random.Random(f"{SEED}{lg}{k}{s}")), rnd)) for s in range(NPART)); row.append(m)
            if k == KV: atkv[lg] = m
        md.append(f"| {lg} | {''.join(sorted(V))} | {nc} | {h2(ws):.3f} | {hh:.3f} | " + " | ".join(f"{x:.3f}" for x in row) + " |")
    best = min(atkv.values())
    v1 = "can reach" if best <= vmax + .1 else "cannot reach" if best > vmax + .3 else "undecided"
    md.append(f"\nPart 1: at k = {KV} the lowest language median is {best:.3f} ({min(atkv, key=atkv.get)}); highest Voynich cell {vmax:.3f}. "
              f"Merged consonants {v1} the Voynich's h2.\n")
    refs = {m: {lg: profile(ws[:HALF], m) for lg, ws in langs.items()} for m in ("full", "core")}
    ctl = {(mod, m): {} for mod in "HM" for m in refs}
    for lg, ws in langs.items():
        V = refs["full"][lg][1]; held = ws[HALF:2 * HALF]
        for mod in "HM":
            g = key_h(V, held, units, rnd) if mod == "H" else key_m(V, held, units, KV, rnd); coded = enc(held, g, rnd); CV = sukhotin(coded)
            for m in refs:
                d = rank(profile(coded, m, CV)[0], refs[m]); r = [l for _, l in d].index(lg) + 1
                ctl[(mod, m)][lg] = dict(rank=r, own=d[r - 1][0], margin=d[1][0] - d[0][0] if r == 1 else 0., best=d[0][1])
    md += ["### Part 2: language from the commonest words' CV templates, H and M controls\n",
           "| Model | Mode | Own first | Own top 3 | Own JSD q95 | max | Median margin | Control |", "|---|---|---:|---:|---:|---:|---:|---|"]
    cal = {}
    for (mod, m), c in ctl.items():
        f1 = sum(x["rank"] == 1 for x in c.values()) / len(c); f3 = sum(x["rank"] <= 3 for x in c.values()) / len(c)
        owns = sorted(x["own"] for x in c.values()); q95 = owns[min(len(owns) - 1, int(.95 * len(owns)))]
        mm = statistics.median([x["margin"] for x in c.values() if x["rank"] == 1] or [0.]); good = f1 >= .7 and f3 >= .9
        cal[(mod, m)] = (q95, owns[-1], mm, good)
        md.append(f"| {mod} | {m} | {f1:.0%} | {f3:.0%} | {q95:.3f} | {owns[-1]:.3f} | {mm:.3f} | {'pass' if good else 'FAIL'} |")
    md += ["\n| Cell | Variant | 1st | JSD | 2nd | JSD | 3rd | JSD |", "|---|---|---|---:|---|---:|---|---:|"]
    bestv = {}
    for (k, lg, var), ws in vy.items():
        d = rank(profile(ws, VARIANTS[var])[0], refs[VARIANTS[var]]); bestv[(k, lg, var)] = d
        md.append(f"| {k} {lg} | {var} | " + " | ".join(f"{l} | {x:.3f}" for x, l in d[:3]) + " |")
    verdicts = []
    for lg in "AB":
        for var in ("midline", "core"):
            m = VARIANTS[var]; ps = [cal[(mod, m)] for mod in "HM" if cal[(mod, m)][3]]; z, i = bestv[("ZL", lg, var)], bestv[("IT", lg, var)]
            if not ps: v = "control-failed"
            elif z[0][1] == i[0][1] and all(d[0][0] <= min(p[0] for p in ps) and d[1][0] - d[0][0] >= max(p[2] for p in ps) for d in (z, i)): v = f"match {z[0][1]}"
            elif all(d[0][0] > max(p[1] for p in ps) for d in (z, i)): v = "no language matches"
            else: v = "undecided"
            verdicts.append(f"{lg} {var}: {v}")
    md.append(f"\nVerdict. Part 1: merged consonants {v1} the Voynich's h2. Part 2: " + "; ".join(verdicts) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))

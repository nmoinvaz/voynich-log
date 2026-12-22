"""T540: at which slot boundary do slot-regular hapax split into two common words? Plan and rule: results/t540/plan.md.
Usage: t540_split_slots.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, random, re, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t504_deck_fusion as R  # noqa: E402
import t518_slot_target as T  # noqa: E402
import t463_slots as S  # noqa: E402
import t529_irregular_splits as X  # noqa: E402

SC, U = R.SC, R.U
NULL_DRAWS, PLANT_N, PLANT_RANK = 10000, 450, 5
md = []
UNITS = ["ckh", "cfh", "cth", "cph", "ch", "sh", "c", "h", "eee", "ee", "iii", "ii"]
TO = dict(zip(UNITS, ["K", "F", "T", "P", "C", "S", "0", "0", "B", "E", "U", "J"]))
PAT = re.compile("|".join(UNITS))


def P(s=""): md.append(s); print(s, flush=True)


def element_slots(w):
    """Slot index (0-11) of each glyph-tuple element of a slot-regular word, else None. Multi-element slot glyphs
    (ee, eee, ii, iii) give all their elements one slot."""
    flat = "".join(w)
    owner = [i for i, g in enumerate(w) for _ in g]
    chars, own, pos = [], [], 0
    while pos < len(flat):
        m = PAT.match(flat, pos)
        n = len(m[0]) if m else 1
        chars.append(TO[m[0]] if m else flat[pos]); own.append(range(owner[pos], owner[pos + n - 1] + 1))
        pos += n
    s = "".join(chars)
    if s != S.eva_to_slot(flat) or not S.eva_to_slot(flat): return None
    slot_of, rest, k = [], s, 0
    for si, slot in enumerate(S.SLOTS):
        if not rest[k:]: break
        for c in slot:
            if rest[k:].startswith(c): slot_of.append(si); k += len(c); break
    if k != len(rest): return None
    out = [None] * len(w)
    for si, o in zip(slot_of, own):
        for e in o:
            if out[e] is None: out[e] = si
    return out if None not in out else None


def cuts(w, common):
    return [i for i in range(1, len(w)) if w[:i] in common and w[i:] in common]


def analyze(words):
    """Regular hapax, their splits, and the per-hapax data the null needs."""
    c = Counter(words); common = {w for w, n in c.items() if n >= 5}
    reg, spl, dist, mism = 0, [], Counter(), 0
    for w, n in c.items():
        if n != 1: continue
        if not S.eva_to_slot("".join(w)) or S.classify_word(S.eva_to_slot("".join(w)))[0] != "R": continue
        reg += 1
        es = element_slots(w)
        if es is None: mism += 1; continue
        cs = cuts(w, common)
        if not cs: continue
        allb = [(es[i - 1], es[i]) for i in range(1, len(w))]
        spl.append(dict(w=w, cuts=cs, bounds=[allb[i - 1] for i in cs], allb=allb))
        for b in spl[-1]["bounds"]: dist[b] += 1 / len(cs)
    return dict(reg=reg, spl=spl, dist=dist, mism=mism, common=common, counter=c)


def top(dist, n_split, k=1):
    return [(b, v / n_split) for b, v in dist.most_common(k)]


def null_test(a, targets, draws=NULL_DRAWS, seed=540):
    """Each split hapax gets one uniform cut among all its glyph boundaries. Returns null max shares, mean shares, and
    one-sided p for observed max and for each target pair."""
    spl, n = a["spl"], len(a["spl"])
    rnd = random.Random(seed)
    obs = top(a["dist"], n)[0][1]
    ge_max, ge_t, sum_t, nulls_max = 0, Counter(), Counter(), []
    exp = Counter()
    for _ in range(draws):
        cnt = Counter(h["allb"][rnd.randrange(len(h["allb"]))] for h in spl)
        mx = max(cnt.values()) / n; nulls_max.append(mx); ge_max += mx >= obs
        for t in targets:
            v = cnt[t] / n; sum_t[t] += v; ge_t[t] += v >= a["dist"][t] / n
        for b, v in cnt.items(): exp[b] += v
    nulls_max.sort()
    return dict(p_max=(ge_max + 1) / (draws + 1), null_max_median=nulls_max[draws // 2], null_max_p99=nulls_max[int(draws * .99)],
                p_t={t: (ge_t[t] + 1) / (draws + 1) for t in targets},
                exp={b: v / draws / n for b, v in exp.items()})


def lab(b): return f"{b[0] + 1}|{b[1] + 1}"


def verdict_rule(res):
    tops = {L: top(res[L]["a"]["dist"], len(res[L]["a"]["spl"]))[0] for L in "AB"}
    same = tops["A"][0] == tops["B"][0]
    fav = same and all(tops[L][1] >= .5 and res[L]["nt"]["p_t"][tops[L][0]] < .01 and res[L]["nt"]["p_max"] < .01 for L in "AB")
    ref = all(tops[L][1] <= .25 for L in "AB")
    return ("favored" if fav else "refuted" if ref else "undecided"), tops, same


def random_joins(a, rnd):
    """All regular joins u+v of two common types that are new types: {pair at the join: [word, ...]}."""
    com = sorted(a["common"]); out, seen = {}, set(a["counter"])
    for u in com:
        for v in com:
            w = u + v
            if w in seen: continue
            es = element_slots(w) if S.eva_to_slot("".join(w)) and S.classify_word(S.eva_to_slot("".join(w)))[0] == "R" else None
            if es is None: continue
            out.setdefault((es[len(u) - 1], es[len(u)]), []).append(w)
    return out


def main():
    R.setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True)
    VOY = {L: SC.words(SC.structure(L)) for L in "AB"}
    P("# T540 results: where do slot-regular hapax split into two common words?\n")
    P("Plan and rule: `plan.md`. Slots are numbered 1 to 12; a boundary `a|b` is (slot of part 1's last glyph | slot of part 2's first glyph).\n")
    P("## Controls\n")
    v = {L: T.score(VOY[L]) for L in "AB"}
    c1 = all((round(v[L]["tok_R"], 1), round(v[L]["typ_R"], 1)) == w for L, w in (("A", (80.8, 50.4)), ("B", (85.0, 49.6))))
    P("1. Voynich regular tokens / types: " + ", ".join(f"{L} {v[L]['tok_R']:.1f} / {v[L]['typ_R']:.1f}" for L in "AB") + f" ({'pass' if c1 else 'FAIL'})")
    mv = {L: X.measure(VOY[L]) for L in "AB"}
    a = {L: analyze(VOY[L]) for L in "AB"}
    c2 = ((round(mv["A"]["split_all"], 1), round(mv["B"]["split_all"], 1)) == (33.2, 41.2)
          and tuple(mv[L]["R"][0] for L in "AB") == (776, 1161)
          and (round(X.share(mv["A"]["R"]), 1), round(X.share(mv["B"]["R"]), 1)) == (36.6, 40.9))
    P(f"2. T529 numbers: split share of all hapax A {mv['A']['split_all']:.1f}, B {mv['B']['split_all']:.1f}; regular hapax "
      f"A {mv['A']['R'][0]} (split {X.share(mv['A']['R']):.1f}%), B {mv['B']['R'][0]} (split {X.share(mv['B']['R']):.1f}%) ({'pass' if c2 else 'FAIL'})")
    c3 = all(a[L]["mism"] == 0 and a[L]["reg"] == mv[L]["R"][0] and len(a[L]["spl"]) == mv[L]["R"][1] for L in "AB")
    P(f"3. Slot map equals `eva_to_slot`, walk consumes every regular hapax: unmapped A {a['A']['mism']}, B {a['B']['mism']}; "
      f"split hapax here A {len(a['A']['spl'])}, B {len(a['B']['spl'])} vs T529 {mv['A']['R'][1]}, {mv['B']['R'][1]} ({'pass' if c3 else 'FAIL'})")

    rj, c4, c5 = {}, True, True
    for L in "AB":
        rnd = random.Random(5400 + ord(L))
        rj[L] = random_joins(a[L], rnd)
        ranked = sorted(rj[L].items(), key=lambda kv: -len(kv[1]))
        pair, avail = ranked[PLANT_RANK - 1][0], ranked[PLANT_RANK - 1][1]
        n = min(PLANT_N, len(avail)); plant = rnd.sample(avail, n)
        ap = analyze(VOY[L] + plant)
        np_ = len(ap["spl"]); t = top(ap["dist"], np_, 2)
        nt = null_test(ap, [pair], draws=2000)
        cap = n / (n + len(a[L]["spl"])); ok4 = t[0][0] == pair and t[0][1] >= .85 * cap and nt["p_t"][pair] < .01 and n >= 200
        allp = [w for ws in rj[L].values() for w in ws]
        plant2 = rnd.sample(allp, PLANT_N)
        an = analyze(VOY[L] + plant2); tn = top(an["dist"], len(an["spl"]), 2)
        ok5 = tn[0][1] < .5
        c4 &= ok4; c5 &= ok5
        P(f"4{L}. Planted boundary {lab(pair)} ({n} of {len(avail)} available joins): top {lab(t[0][0])} share {t[0][1]:.1%} (cap {cap:.1%}; next {lab(t[1][0])} {t[1][1]:.1%}), "
          f"p {nt['p_t'][pair]:.4f} ({'pass' if ok4 else 'FAIL'})")
        P(f"5{L}. Planted random joins ({PLANT_N}): top boundary {lab(tn[0][0])} share {tn[0][1]:.1%}, next {lab(tn[1][0])} {tn[1][1]:.1%} ({'pass' if ok5 else 'FAIL'})")
    P("")
    ok = c1 and c2 and c3 and c4 and c5
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    if not ok:
        P("Verdict: control-failed. Voynich not scored.")
        (OUT / "t540.md").write_text("\n".join(md) + "\n"); return

    P("## Boundary distribution of regular hapax splits\n")
    res = {}
    for L in "AB":
        n = len(a[L]["spl"]); t0 = top(a[L]["dist"], n)[0][0]
        res[L] = dict(a=a[L])
    topsAB = {top(a[L]["dist"], len(a[L]["spl"]))[0][0] for L in "AB"}
    for L in "AB":
        res[L]["nt"] = null_test(a[L], sorted(topsAB | {b for b, _ in top(a[L]["dist"], len(a[L]["spl"]), 12)}))
    verdict, tops, same = verdict_rule(res)
    for L in "AB":
        n = len(a[L]["spl"]); nt = res[L]["nt"]
        multi = sum(len(h["cuts"]) > 1 for h in a[L]["spl"])
        P(f"### Section {L}: {n} split hapax of {a[L]['reg']} regular ({100 * n / a[L]['reg']:.1f}%); {multi} have more than one valid cut\n")
        P(f"Max boundary share {tops[L][1]:.1%} at {lab(tops[L][0])}; null max share median {nt['null_max_median']:.1%}, 99th pct {nt['null_max_p99']:.1%}; "
          f"p(max) {nt['p_max']:.4f}.\n")
        P("| Boundary (last slot of part 1 \\| first slot of part 2) | Splits (weighted) | Share | Null expected share | p (share >= observed) |\n|---|---:|---:|---:|---:|")
        for b, s in top(a[L]["dist"], n, 12):
            P(f"| {lab(b)} | {a[L]['dist'][b]:.1f} | {s:.1%} | {nt['exp'].get(b, 0):.1%} | {nt['p_t'][b]:.4f} |")
        P("")
        m1, m2 = Counter(), Counter()
        for b, w in a[L]["dist"].items(): m1[b[0]] += w; m2[b[1]] += w
        P("Marginals, share of splits: last slot of part 1 " + ", ".join(f"{k + 1}: {m1[k] / n:.0%}" for k in sorted(m1)) +
          "; first slot of part 2 " + ", ".join(f"{k + 1}: {m2[k] / n:.0%}" for k in sorted(m2)) + "\n")
    P("## Verdict\n")
    P(f"- Top boundary: A {lab(tops['A'][0])} ({tops['A'][1]:.1%}), B {lab(tops['B'][0])} ({tops['B'][1]:.1%}); same boundary: {same}.")
    P(f"- Rule: favored needs the same boundary >= 50% in both with p < .01; refuted needs no boundary above 25% in either.")
    P(f"- Verdict: {verdict}\n")

    P("## Exploratory (chosen after the rule was fixed; decides nothing)\n")
    P("### Random-join model: every regular join u+v of two common types that is not already a type, type-weighted, same boundary labels\n")
    P("| Boundary | A observed | A random joins | B observed | B random joins |\n|---|---:|---:|---:|---:|")
    tot = {L: sum(len(x) for x in rj[L].values()) for L in "AB"}
    keys = sorted({b for L in "AB" for b, _ in top(a[L]["dist"], len(a[L]["spl"]), 6)} |
                  {b for L in "AB" for b, _ in sorted(rj[L].items(), key=lambda kv: -len(kv[1]))[:3]}, key=lambda b: -a["B"]["dist"][b])
    for b in keys:
        P(f"| {lab(b)} | " + " | ".join(f"{a[L]['dist'][b] / len(a[L]['spl']):.1%} | {len(rj[L].get(b, [])) / tot[L]:.1%}" for L in "AB") + " |")
    P(f"\n(Random joins: A {tot['A']:,}, B {tot['B']:,} types.)\n")
    P("### Cuts by hapax length, and the unique-cut hapax only\n")
    P("| Section | Subset | Split hapax | Top boundary | Share |\n|---|---|---:|---|---:|")
    for L in "AB":
        for name, f in (("3-5 glyphs", lambda h: len(h["w"]) <= 5), ("6-7", lambda h: 6 <= len(h["w"]) <= 7), ("8+", lambda h: len(h["w"]) >= 8),
                        ("one valid cut", lambda h: len(h["cuts"]) == 1)):
            sub = [h for h in a[L]["spl"] if f(h)]
            d = Counter()
            for h in sub:
                for b in h["bounds"]: d[b] += 1 / len(h["cuts"])
            if sub:
                b, s = top(d, len(sub))[0]; P(f"| {L} | {name} | {len(sub)} | {lab(b)} | {s:.1%} |")
    P("\n### Cuts inside one slot glyph (ee, ii, ...): share of splits\n")
    for L in "AB":
        inside = sum(w for b, w in a[L]["dist"].items() if b[0] == b[1])
        P(f"- {L}: {inside:.1f} of {len(a[L]['spl'])} ({inside / len(a[L]['spl']):.1%})")
    (OUT / "t540.md").write_text("\n".join(md) + "\n")
    js = dict(verdict=verdict, same=same,
              dist={L: {lab(b): w for b, w in a[L]["dist"].most_common()} for L in "AB"},
              n_split={L: len(a[L]["spl"]) for L in "AB"}, n_reg={L: a[L]["reg"] for L in "AB"},
              p_max={L: res[L]["nt"]["p_max"] for L in "AB"})
    (OUT / "t540.json").write_text(json.dumps(js, indent=1) + "\n")


if __name__ == "__main__":
    main()

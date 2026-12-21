"""T424b: castled pairs. If the scribe castles some tokens by whim, a common word should occur both plain and castled.
Scribe's process: as T424a (consonants to the two ends, vowels to the middle, each class in order; moves half and edge), applied to
a share p of tokens at random, then each letter written as one glyph. A scribe who castles a fixed list of words every time leaves no
pairs, and a homophonic key or an end glyph that adapts to the neighbors breaks exact pairs; this test sees none of those.
Measure. Classes: Sukhotin's split re-derived on each text. For every word type w with >= 3 tokens whose castled form c(w) differs
from w: A(w) = the distinct arrangements of w's symbols with c(w)'s class template (a(w) of them, c(w) among them); h(w) = how many of
them are attested types. Null: c(w) is no likelier to be attested than any other arrangement with its template, so it is attested
with probability q = h/a. K = types whose c(w) is attested; E = sum of q; z = (K - E) / sqrt(sum q(1 - q)).
Panel: T424a's 17 texts (16 Bible languages and Pliny NH 20-27, 40,000 words). Voynich: ZL and IT2a, A and B (glyph units).
Rule, fixed before running.
  Negative control: panel texts at p = 0 give z < 3 in >= 15 of 17 under each move.
  Positive control: panel texts with p = .10 planted give z >= 3 in >= 16 of 17 under each move; and the Voynich cells with p = .10
  planted (castled under their own Sukhotin split, split re-derived after planting) give z >= 3 in all four cells.
  Control-failed if any of these fails.
  Voynich: "castled pairs present" if z >= 3 in all four cells under one move; "no castled pairs" if z < 3 in all four cells under
  both moves; otherwise undecided. Power: the smallest rate in .02, .05, .10, .20 planted into the Voynich that gives z >= 3 in all
  four cells; with "no castled pairs", token-level castling at that rate or above is excluded.
Exploratory (decided before running, not scored): the same count with Stolfi's layers as the classes (gallows and benches, ch, sh
and e as the class castling gathers in the middle; every other unit as the ends).
Exploratory (added after seeing the scored result): finer planted rates (.005, .01) with the excess K - E, to size the allowed rate;
and two placebo moves that also keep each class's order but are not castling (all consonants first; all consonants last), to see
whether the Voynich's excess comes from castling or from its rigid glyph order favoring any order-keeping rearrangement.
Usage: t424b_castled_pairs.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t223_solver3 import pliny  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import sukhotin  # noqa: E402
from t424a_castle_placement import FILES, NW, PANEL, SEED, bible, castle  # noqa: E402

MINC, PLANT, RATES = 3, .10, (.02, .05, .10, .20)
CENTER = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh", "ch", "sh", "e"}


def tmpl(w, V): return tuple(s in V for s in w)


def arrangements(w, V):
    cs = collections.Counter(s for s in w if s not in V); vs = collections.Counter(s for s in w if s in V)
    def mult(c): return math.factorial(sum(c.values())) // math.prod(math.factorial(x) for x in c.values())
    return mult(cs) * mult(vs)


def move_fn(w, move, V):
    if move == "front": return tuple(x for x in w if x not in V) + tuple(x for x in w if x in V)
    if move == "back": return tuple(x for x in w if x in V) + tuple(x for x in w if x not in V)
    return castle(w, move, V)


def pairs(words, V, move):
    tc = collections.Counter(words); groups = collections.defaultdict(list)
    for u in tc: groups[tuple(sorted(u))].append(u)
    K = E = var = 0.; n = 0; ex = []
    for w, c in tc.items():
        if c < MINC: continue
        cw = move_fn(w, move, V)
        if cw == w: continue
        T = tmpl(cw, V); a = arrangements(w, V); h = sum(1 for u in groups[tuple(sorted(w))] if tmpl(u, V) == T)
        q = h / a; n += 1; hit = cw in tc; K += hit; E += q; var += q * (1 - q)
        if hit: ex.append((c, w, cw, tc[cw]))
    z = (K - E) / math.sqrt(var) if var > 0 else 0.
    return dict(K=int(K), E=E, z=z, n=n, ex=sorted(ex, reverse=True)[:6])


def plant(words, p, move, V, rnd):
    return [castle(w, move, V) if rnd.random() < p else w for w in words]


def j(w): return "".join(w)


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    texts = {lg: bible(bib, lg)[:NW] for lg in PANEL}; texts["Pliny NH 20-27"] = [tuple(w) for w in pliny(dl, range(20, 28))][:NW]
    TV = set("aeiouy"); res = {}
    for name, ws in texts.items():
        for move in ("half", "edge"):
            res[(name, move, 0)] = pairs(ws, sukhotin(ws), move)
            pw = plant(ws, PLANT, move, TV, random.Random(f"{SEED}b{name}{move}")); res[(name, move, PLANT)] = pairs(pw, sukhotin(pw), move)
        print(name, file=sys.stderr, flush=True)
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": vy[f"{k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    vres, vpl, stl = {}, {}, {}
    for c, ws in vy.items():
        V = sukhotin(ws)
        for move in ("half", "edge"):
            vres[(c, move)] = pairs(ws, V, move)
            for r in RATES:
                pw = plant(ws, r, move, V, random.Random(f"{SEED}v{c}{move}{r}")); vpl[(c, move, r)] = pairs(pw, sukhotin(pw), move)
            stl[(c, move)] = pairs(ws, CENTER, move)
    neg = {m: sum(res[(n, m, 0)]["z"] < 3 for n in texts) for m in ("half", "edge")}
    pos = {m: sum(res[(n, m, PLANT)]["z"] >= 3 for n in texts) for m in ("half", "edge")}
    vpos = all(vpl[(c, m, PLANT)]["z"] >= 3 for c in vy for m in ("half", "edge"))
    ok = all(v >= 15 for v in neg.values()) and all(v >= 16 for v in pos.values()) and vpos
    md = ["## T424b: castled pairs\n", f"Types with >= {MINC} tokens whose castled form differs; K = castled forms attested, E = expected under "
          "the same-template arrangement null.\n", "### Controls: panel texts\n",
          "| Text | Move | Types tested | K, p=0 | E, p=0 | z, p=0 | K, p=.10 | E, p=.10 | z, p=.10 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for n in texts:
        for m in ("half", "edge"):
            a, b = res[(n, m, 0)], res[(n, m, PLANT)]
            md.append(f"| {n} | {m} | {a['n']:,} | {a['K']} | {a['E']:.1f} | {a['z']:.1f} | {b['K']} | {b['E']:.1f} | {b['z']:.1f} |")
    md.append(f"\nNegative control (z < 3 at p = 0, bar 15/17): half {neg['half']}/17, edge {neg['edge']}/17. Positive control "
              f"(z >= 3 at p = .10, bar 16/17): half {pos['half']}/17, edge {pos['edge']}/17. Voynich planted at .10, all four cells z >= 3: "
              f"{'yes' if vpos else 'no'}. Controls: {'pass' if ok else 'FAIL'}.\n")
    md += ["### Voynich (Sukhotin's split) and planted rates\n",
           "| Cell | Move | Types tested | K | E | z | " + " | ".join(f"z planted {r:.2f}" for r in RATES) + " |", "|---|---|---:|---:|---:|---:|" + "---:|" * len(RATES)]
    for c in vy:
        for m in ("half", "edge"):
            a = vres[(c, m)]
            md.append(f"| {c} | {m} | {a['n']:,} | {a['K']} | {a['E']:.1f} | {a['z']:.1f} | " + " | ".join(f"{vpl[(c, m, r)]['z']:.1f}" for r in RATES) + " |")
    md += ["\nAttested castled forms, ZL (count of plain, plain, castled, count of castled):\n"]
    for c in ("ZL A", "ZL B"):
        for m in ("half", "edge"):
            md.append(f"- {c} {m}: " + (", ".join(f"{x} {j(w)} -> {j(cw)} {y}" for x, w, cw, y in vres[(c, m)]["ex"]) or "none"))
    md += ["\n### Exploratory: Stolfi's layers as the classes (gallows, benches, ch, sh, e gathered in the middle)\n",
           "| Cell | Move | Types tested | K | E | z |", "|---|---|---:|---:|---:|---:|"]
    for c in vy:
        for m in ("half", "edge"):
            a = stl[(c, m)]; md.append(f"| {c} | {m} | {a['n']:,} | {a['K']} | {a['E']:.1f} | {a['z']:.1f} |")
    md += ["\nAttested castled forms, Stolfi classes, ZL:\n"]
    for c in ("ZL A", "ZL B"):
        md.append(f"- {c} half: " + (", ".join(f"{x} {j(w)} -> {j(cw)} {y}" for x, w, cw, y in stl[(c, 'half')]["ex"]) or "none"))
    md += ["\n### Exploratory, added after seeing the scored result: finer planted rates and placebo moves (Sukhotin's split)\n",
           "| Cell | Move | K - E observed | K - E planted .005 | z | K - E planted .01 | z | K - E planted .02 | z |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c, ws in vy.items():
        V = sukhotin(ws)
        for m in ("half", "edge"):
            row = [vres[(c, m)]]
            for r in (.005, .01):
                pw = plant(ws, r, m, V, random.Random(f"{SEED}x{c}{m}{r}")); row.append(pairs(pw, sukhotin(pw), m))
            row.append(vpl[(c, m, .02)])
            md.append(f"| {c} | {m} | {row[0]['K'] - row[0]['E']:.1f} | " + " | ".join(f"{x['K'] - x['E']:.1f} | {x['z']:.1f}" for x in row[1:]) + " |")
    md += ["\n| Cell | Placebo move | Types tested | K | E | z |", "|---|---|---:|---:|---:|---:|"]
    for c, ws in vy.items():
        V = sukhotin(ws)
        for m in ("front", "back"):
            a = pairs(ws, V, m); md.append(f"| {c} | {m} | {a['n']:,} | {a['K']} | {a['E']:.1f} | {a['z']:.1f} |")
    for n in ("Latin", "Italian", "Pliny NH 20-27"):
        V = sukhotin(texts[n])
        for m in ("front", "back"):
            a = pairs(texts[n], V, m); md.append(f"| {n} (p = 0) | {m} | {a['n']:,} | {a['K']} | {a['E']:.1f} | {a['z']:.1f} |")
    zs = [vres[(c, m)]["z"] for c in vy for m in ("half", "edge")]
    power = next((r for r in RATES if all(vpl[(c, m, r)]["z"] >= 3 for c in vy for m in ("half", "edge"))), None)
    if not ok: verdict = "control-failed"
    elif any(all(vres[(c, m)]["z"] >= 3 for c in vy) for m in ("half", "edge")): verdict = "castled pairs present"
    elif all(z < 3 for z in zs): verdict = "no castled pairs"
    else: verdict = "undecided"
    md.append(f"\nPower: smallest planted rate found in all four cells under both moves: {power}.\n\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))

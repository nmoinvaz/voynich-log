"""T424c: castling then a cipher. Does a scribe who castles every word and then writes it with a glyph key produce the Voynich's
sorted glyph order and end lock?
Scribe's process: castle every word as a fixed rule (T424a's half and edge moves on a e i o u y), then write each letter with a
homophonic key (several glyphs per letter, one chosen at random each time; T391's key onto 28 Voynich units) or a verbose key (each
letter one fixed Voynich glyph group from the Voynich's own pair merges; T391's, seed 1). Without a key nothing changes but the order.
Measures, all class-free except A*:
  OI, order rigidity: over every pair of different symbols in one word token, the share of pairs in the pair's commoner order
     (1 = every two symbols always come in one order, as if sorted).
  PI, place rigidity: for words of 3+ symbols, the information a symbol carries about its place (first, interior, last) over the
     place's entropy.
  MF, end lock (T402): mean P(word-final | last symbol) in windows of 150 words.
  A*, alternation (T424a; Sukhotin re-derived on each text).
Texts: T424a's 17 panel texts plain and castled; Latin, Italian and German x {no key, homophonic, verbose} x {plain, half, edge};
Voynich ZL and IT2a, A and B; Timm & Schinner's generator and the Naibbe cipher as references.
Rule, fixed before running. Voynich band B(m) = [lowest cell - d, highest cell + d], d = 10% of the natural range of m (17 plain texts).
  Premise check: the Voynich lies outside the natural range on OI or PI (the sorting is visible to these measures); if not, the
  sorting comparison is control-failed and only MF and A* are scored.
  Negative control: a homophonic key alone (no castling) moves OI, PI and MF by less than d in all three languages; else
  control-failed.
  Verdict: "castling and a key reproduce the Voynich" if some language under some key and move lands inside B on OI, PI, MF and
  A* at once; "castling helps" if no text does, but castling moves the median of the castled texts at least half way toward the
  Voynich band on OI and PI under some key; "castling does not produce the Voynich's sorting" otherwise. Per-measure gaps reported.
Usage: t424c_castle_cipher.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t223_solver3 import pliny  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t391_vowel_placement import homophonic, sukhotin, verbose  # noqa: E402
from t395_slot_columns import timm  # noqa: E402
from t402_end_lock import windows  # noqa: E402
from t424a_castle_placement import FILES, NW, PANEL, SEED, bible, castle, features  # noqa: E402

CODED = ["Latin", "Italian", "German"]
MEAS = ["OI", "PI", "MF", "A*"]
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def oi(words):
    c = collections.Counter()
    for w in words:
        for i in range(len(w)):
            for k in range(i + 1, len(w)):
                if w[i] != w[k]: c[(w[i], w[k])] += 1
    seen, num, den = set(), 0, 0
    for (a, b), x in c.items():
        if (b, a) in seen or (a, b) in seen: continue
        seen.add((a, b)); y = c.get((b, a), 0); num += max(x, y); den += x + y
    return num / den


def pi(words):
    sp = collections.Counter(); pc = collections.Counter(); sc = collections.Counter()
    for w in words:
        if len(w) < 3: continue
        for k, s in enumerate(w):
            pos = 0 if k == 0 else 2 if k == len(w) - 1 else 1; sp[(s, pos)] += 1; pc[pos] += 1; sc[s] += 1
    n = sum(pc.values()); Hp = -sum(v / n * math.log2(v / n) for v in pc.values())
    Hps = -sum(v / n * math.log2(v / sc[s]) for (s, _), v in sp.items())
    return (Hp - Hps) / Hp


def measure(words, rnd):
    return {"OI": oi(words), "PI": pi(words), "MF": windows(words, rnd), "A*": features(words, sukhotin(words))["A*"]}


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    rnd = random.Random(SEED)
    texts = {lg: bible(bib, lg)[:NW] for lg in PANEL}; texts["Pliny NH 20-27"] = [tuple(w) for w in pliny(dl, range(20, 28))][:NW]
    vy = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": vy[f"{k} {lg}"] = [tuple(w) for l in L if l[0] == lg for w in l[2]]
    vw = [w for c, ws in vy.items() if c.startswith("ZL") for w in ws]
    units = [g for g, _ in collections.Counter(g for w in vw for g in w).most_common(28)]
    plain = {n: measure(ws, rnd) for n, ws in texts.items()}; print("plain", file=sys.stderr, flush=True)
    cast = {(n, m): measure([castle(w, m) for w in ws], rnd) for n, ws in texts.items() for m in ("half", "edge")}
    print("castled", file=sys.stderr, flush=True)
    coded = {}
    for lg in CODED:
        for mv in ("plain", "half", "edge"):
            ws = texts[lg] if mv == "plain" else [castle(w, mv) for w in texts[lg]]
            coded[(lg, "homophonic", mv)] = measure(homophonic(ws, units, random.Random(f"{SEED}h{lg}{mv}")), rnd)
            coded[(lg, "verbose", mv)] = measure(verbose(ws, vw, 1), rnd)
        print(lg, file=sys.stderr, flush=True)
    vm = {c: measure(ws, rnd) for c, ws in vy.items()}
    refs = {"Timm & Schinner": measure(timm(repo), rnd),
            "Naibbe (Pliny)": measure([tuple(G.findall(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()], rnd)}
    R = {m: (min(v[m] for v in plain.values()), max(v[m] for v in plain.values())) for m in MEAS}
    d = {m: .1 * (R[m][1] - R[m][0]) for m in MEAS}
    B = {m: (min(v[m] for v in vm.values()) - d[m], max(v[m] for v in vm.values()) + d[m]) for m in MEAS}
    def inb(v, m): return B[m][0] <= v[m] <= B[m][1]
    def gap(x, m): return 0. if B[m][0] <= x <= B[m][1] else min(abs(x - B[m][0]), abs(x - B[m][1]))
    premise = {m: all(not (R[m][0] <= v[m] <= R[m][1]) for v in vm.values()) for m in ("OI", "PI")}
    sort_ok = any(premise.values())
    neg = {m: all(abs(coded[(lg, "homophonic", "plain")][m] - plain[lg][m]) < d[m] for lg in CODED) for m in ("OI", "PI", "MF")}
    neg_ok = all(neg.values())
    md = ["## T424c: castling then a cipher\n", "| Text | " + " | ".join(MEAS) + " |", "|---|" + "---:|" * len(MEAS)]
    def row(name, v): return f"| {name} | " + " | ".join(f"{v[m]:.3f}" for m in MEAS) + " |"
    md += [row(f"Voynich {c}", v) for c, v in vm.items()] + [row(n, v) for n, v in refs.items()]
    md += [f"| Natural range, 17 plain texts | " + " | ".join(f"{R[m][0]:.3f}-{R[m][1]:.3f}" for m in MEAS) + " |",
           f"| Voynich band B (d = 10% of range) | " + " | ".join(f"{B[m][0]:.3f}-{B[m][1]:.3f}" for m in MEAS) + " |"]
    md += ["\n### Panel texts plain and castled (no key)\n", "| Text | " + " | ".join(f"{m} plain / half / edge" for m in MEAS) + " |",
           "|---|" + "---|" * len(MEAS)]
    for n in texts:
        md.append(f"| {n} | " + " | ".join(f"{plain[n][m]:.3f} / {cast[(n, 'half')][m]:.3f} / {cast[(n, 'edge')][m]:.3f}" for m in MEAS) + " |")
    md += ["\n| Median of 17 | " + " | ".join(f"{statistics.median(plain[n][m] for n in texts):.3f} / {statistics.median(cast[(n, 'half')][m] for n in texts):.3f} / "
                                          f"{statistics.median(cast[(n, 'edge')][m] for n in texts):.3f}" for m in MEAS) + " |"]
    md += ["\n### Castling then a key (Latin, Italian, German)\n", "| Language | Key | Move | " + " | ".join(MEAS) + " | Inside B on all four |",
           "|---|---|---|" + "---:|" * len(MEAS) + "---|"]
    allv = {}
    for lg in CODED:
        for key in ("none", "homophonic", "verbose"):
            for mv in ("plain", "half", "edge"):
                v = (plain[lg] if mv == "plain" else cast[(lg, mv)]) if key == "none" else coded[(lg, key, mv)]; allv[(lg, key, mv)] = v
                md.append(f"| {lg} | {key} | {mv} | " + " | ".join(f"{v[m]:.3f}" for m in MEAS) + f" | {'yes' if all(inb(v, m) for m in MEAS) else 'no'} |")
    md += ["\n### Gap to the Voynich band, median over Latin, Italian, German (0 = inside)\n", "| Key | Move | " + " | ".join(MEAS) + " |",
           "|---|---|" + "---:|" * len(MEAS)]
    helps = False
    for key in ("none", "homophonic", "verbose"):
        for mv in ("plain", "half", "edge"):
            md.append(f"| {key} | {mv} | " + " | ".join(f"{statistics.median(gap(allv[(lg, key, mv)][m], m) for lg in CODED):.3f}" for m in MEAS) + " |")
        for mv in ("half", "edge"):
            g0 = {m: statistics.median(gap(allv[(lg, key, 'plain')][m], m) for lg in CODED) for m in ("OI", "PI")}
            g1 = {m: statistics.median(gap(allv[(lg, key, mv)][m], m) for lg in CODED) for m in ("OI", "PI")}
            if all(g0[m] > 0 and g1[m] <= g0[m] / 2 for m in ("OI", "PI")): helps = True
    reproduce = any(all(inb(v, m) for m in MEAS) for k, v in allv.items() if k[2] != "plain")
    md.append(f"\nPremise (Voynich outside the natural range): OI {'yes' if premise['OI'] else 'no'}, PI {'yes' if premise['PI'] else 'no'}. "
              f"Negative control (homophonic key alone moves OI, PI, MF by < d): " + ", ".join(f"{m} {'pass' if neg[m] else 'FAIL'}" for m in neg) + ".\n")
    if not neg_ok: verdict = "control-failed"
    elif not sort_ok: verdict = "control-failed (sorting not visible); MF and A* only"
    elif reproduce: verdict = "castling and a key reproduce the Voynich"
    elif helps: verdict = "castling helps"
    else: verdict = "castling does not produce the Voynich's sorting"
    md.append(f"Verdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))

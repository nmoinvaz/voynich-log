"""T441d: were the Voynich's words made by a designer, or worn down by use? (Zipf's law of abbreviation among content words)

Scribe's process tested: in a language people speak, frequent words wear short (Zipf's law of abbreviation), and a letter cipher
of such a text keeps each word's relative length. A maker who builds words (Wilkins' class codes, Beck's numbers, Hildegard's
coinages) sets their length by the scheme or by whim, not by how often they will be used, so among content words length should
barely follow frequency. Timm (2016, arXiv 1601.07435) and Hermes (2022) note the Voynich's near-binomial word lengths.
Measure: rho = Spearman correlation of a type's log count and its length in symbols, over types with >= 3 tokens ranked below the
50 commonest (the content range; function words and particles left out). Descriptive: the same over all types with >= 3 tokens.
Positive controls (newly made vocabularies from real text): the KJV coded through Roget's Thesaurus (class, section, head digits,
then the word's place in Roget's head as species digits; particles and names as in T441b), and Latin and German with Lingua Ignota
roots (T441c). Negative controls: the 16 natural Bible languages of T441c (each also stands for every letter cipher of itself).
Competing mechanisms, reported against the rule: Naibbe's verbose cipher of Latin, Timm & Schinner's generator.
Sizes: A-like 11,200 and B-like 23,000 tokens; five stretches per Bible text.
Rule, fixed before running. Controls (phase "controls"), at each size: rho_nat = the highest (least negative) natural rho; a
positive group passes if its lowest stretch rho > rho_nat. The class-code group (Roget) and the coined-roots group (both Lingua
Ignota texts) are judged apart; if neither passes at a size, control-failed and the Voynich is not scored. Voynich (phase
"score"; ZL, IT2a x A, B): with rho_pos = the lowest rho of the passing groups at the cell's size, "made vocabulary" if
rho >= (rho_nat + rho_pos)/2 in all four cells, "worn vocabulary" if rho <= rho_nat in all four, otherwise undecided. If Naibbe or
Timm lands at or above that midpoint, the verdict says the test does not separate a made vocabulary from that mechanism.
Usage: t441d_brevity.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, math, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t441b_taxonomy import CLOSE, FUNC, HEAD, ROGET, ROMAN, b8, lookup  # noqa: E402
from t441c_invented_roots import GER_E, GER_F, LAT_E, LAT_F, NATURAL, SIZES, lingua_ignota, relexify, stretches  # noqa: E402

TOPSKIP, MINC = 50, 3


def roget_pos(dl):
    cls = sec = 0; heads, cur, best, pos = {}, None, {}, 0
    for raw in (Path(dl) / ROGET).read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        m = re.match(r"^CLASS ([IVX]+)$", s)
        if m: cls, sec = ROMAN[m[1]], 0; continue
        if re.match(r"^SECTION [IVX]+\.?$", s): sec += 1; continue
        m = HEAD.match(s)
        if m and cls: cur = int(m[1]); heads[cur] = (cls, sec); s = m[3]; pos = 0
        if cur is None: continue
        s = re.sub(r"\[[^\]]*\]|\([^)]*\)|&c|\b(N|V|Adj|Adv|Phr|Int)\.", " ", s)
        for item in re.split(r"[,;.]", s):
            t = item.strip().lower()
            if re.fullmatch(r"[a-z]{2,}", t) and (t not in best or (pos, cur) < best[t]): best[t] = (pos, cur)
            pos += 1
    return best, heads


def roget_fixed(ws, dl):
    best, heads = roget_pos(dl); wh = {t: h for t, (p, h) in best.items()}
    sec_heads = collections.defaultdict(list)
    for h, (c, s) in sorted(heads.items()): sec_heads[(c, s)].append(h)
    names, parts, out, prev = {}, {}, [], "z0"
    for w in ws:
        if w in FUNC:
            parts.setdefault(w, len(parts)); core, close = ["P"] + b8(parts[w], 2), "z0"
        else:
            lem, suf = lookup(w, wh)
            if lem is None: names.setdefault(w, len(names)); core, close = ["N"] + b8(names[w], 3), "z0"
            else:
                p, h = best[lem]; c, s = heads[h]
                core, close = ["C%d" % c, str(s % 8)] + b8(sec_heads[(c, s)].index(h), 2) + b8(p), CLOSE[suf]
        out.append(tuple(["s" + prev[-1]] + core + [close])); prev = close
    return out


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0.] * len(xs); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]: j += 1
        for k in range(i, j + 1): r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b); ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.


def brevity(ws, skip=TOPSKIP):
    c = collections.Counter(ws); typ = [w for w, n in c.most_common() if n >= MINC][skip:]
    return spearman([math.log(c[w]) for w in typ], [len(w) for w in typ]), len(typ)


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    li = lingua_ignota(dl); tup = lambda ws: [tuple(w) for w in ws]
    lat = norm(bible_u(bib, "Latin")); ger = bible_u(bib, "German")
    groups = {"class code": {"Roget-coded KJV": roget_fixed(bible_u(bib, "English"), dl)},
              "coined roots": {"Latin with Lingua Ignota roots": tup(relexify(lat, LAT_F, LAT_E, li)), "German with Lingua Ignota roots": tup(relexify(ger, GER_F, GER_E, li))},
              "natural": {n: tup(norm(bible_u(bib, n)) if n == "Latin" else bible_u(bib, n)) for n in NATURAL},
              "competing": {"Naibbe verbose cipher": [tuple(mx.vx.glyphs(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()],
                            "Timm & Schinner generator": [tuple(mx.vx.glyphs(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]}}
    md = ["## T441d: law of abbreviation among content words\n",
          f"rho = Spearman(log count, length) over types with >= {MINC} tokens below the {TOPSKIP} commonest; rho_all keeps the commonest.\n",
          "| Group | Text | Size | Stretches | Types | rho mean | rho range | rho_all mean |", "|---|---|---|---:|---:|---:|---:|---:|"]
    res = {}
    for size, n in SIZES.items():
        for g, texts in groups.items():
            for name, ws in texts.items():
                st = stretches(ws, n)
                if not st: continue
                r = [brevity(s) for s in st]; ra = [brevity(s, 0)[0] for s in st]; res[(size, g, name)] = [x for x, _ in r]
                md.append(f"| {g} | {name} | {size} | {len(st)} | {statistics.mean(t for _, t in r):.0f} | {statistics.mean(x for x, _ in r):+.3f} | "
                          f"{min(x for x, _ in r):+.3f} to {max(x for x, _ in r):+.3f} | {statistics.mean(ra):+.3f} |")
                print(name, size, file=sys.stderr, flush=True)
    md.append(""); bounds = {}
    for size in SIZES:
        nat = max(x for (s, g, _), v in res.items() if s == size and g == "natural" for x in v)
        passing = {g: min(x for (s, gg, _), v in res.items() if s == size and gg == g for x in v) for g in ("class code", "coined roots")}
        ok = {g: v > nat for g, v in passing.items()}
        pos = min([v for g, v in passing.items() if ok[g]], default=None); bounds[size] = (nat, pos)
        md.append(f"Size {size}: highest natural rho {nat:+.3f}; lowest class-code rho {passing['class code']:+.3f} ({'pass' if ok['class code'] else 'FAIL'}); "
                  f"lowest coined-roots rho {passing['coined roots']:+.3f} ({'pass' if ok['coined roots'] else 'FAIL'}).")
    allok = all(p is not None for _, p in bounds.values())
    md.append(f"\nControls: {'pass' if allok else 'FAIL'} (at least one positive group passes at each size).\n")
    if phase == "score" and allok:
        md += ["| Voynich | Tokens | Types | rho | rho_all | Cell |", "|---|---:|---:|---:|---:|---|"]; cells = []
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                ws = [tuple(w) for l in L if l[0] == lg for w in l[2]]; r, nt = brevity(ws); nat, pos = bounds[lg]
                cell = "made" if r >= (nat + pos) / 2 else "worn" if r <= nat else "between"; cells.append(cell)
                md.append(f"| {k} {lg} | {len(ws):,} | {nt} | {r:+.3f} | {brevity(ws, 0)[0]:+.3f} | {cell} |")
        verdict = {"made": "made vocabulary", "worn": "worn vocabulary"}.get(cells[0], "undecided") if len(set(cells)) == 1 else "undecided"
        comp = [name for (s, g, name), v in res.items() if g == "competing" and statistics.mean(v) >= (bounds[s][0] + bounds[s][1]) / 2]
        md.append(f"\nVerdict: {verdict}." + (f" Not separated from: {', '.join(sorted(set(comp)))} (at or above the midpoint)." if comp and verdict == "made vocabulary" else ""))
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))

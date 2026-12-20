"""T201-T205: second-word one-offs, page turns vs same section and hand, label o- prefix,
first-line glyph pairs, recheck after the ligature fix.
Usage: t201_205.py REPO BIBLES WORK DL"""
import csv, html, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t156_161 import voy_paras, latin_paras, apicius, js  # noqa: E402
from t184_192 import paras_with_page  # noqa: E402
from t093_094_145_146_148 import label_words  # noqa: E402

def pf(w): return any("p" in g or "f" in g for g in w)

def length_matched(flags, ref):
    """Share of True in flags (list of (length, bool)), reweighted to ref's length counts."""
    bl = defaultdict(list)
    for l, f in flags: bl[l].append(f)
    tot = wsum = 0
    for l, n in Counter(ref).items():
        if bl.get(l): tot += n * sum(bl[l]) / len(bl[l]); wsum += n
    return tot / wsum

def t201():
    print("## T201: why are paragraph second words one-offs?\n\nWords with p or f removed; other groups reweighted to the second words' lengths.\n")
    print("| Language | Group | Words | Mean glyphs | One-off share (raw) | One-off share (length-matched) |\n|---|---|---:|---:|---:|---:|")
    res = {}
    for L in "AB":
        P = voy_paras(L); cc = Counter(w for p in P for ln in p for w in ln)
        sec = [p[0][1] for p in P if len(p[0]) > 2 and not pf(p[0][1])]
        groups = [("Paragraph second words", sec),
                  ("Mid-line words, lines 2+ (the rule's comparison)", [w for p in P for ln in p[1:] for w in ln[1:-1] if not pf(w)]),
                  ("Second words of lines 2+", [ln[1] for p in P for ln in p[1:] if len(ln) > 2 and not pf(ln[1])]),
                  ("First-line words, position 3 on", [w for p in P for w in p[0][2:-1] if not pf(w)])]
        ref = [len(w) for w in sec]
        for name, ws in groups:
            raw = sum(cc[w] == 1 for w in ws) / len(ws); m = length_matched([(len(w), cc[w] == 1) for w in ws], ref)
            res[(L, name)] = (raw, m)
            print(f"| {L} | {name} | {len(ws):,} | {sum(map(len, ws)) / len(ws):.2f} | {raw:.1%} | {m:.1%} |")
    print(); return res

def turn_test(pages, order, strat, reps=200, seed=2):
    """pages: {page: [Counter per paragraph]} (paragraphs >= 20 words). Mean JS of page turns vs stratum-matched pairs."""
    pos = {p: i for i, p in enumerate(order)}
    first = {p: v[0] for p, v in pages.items() if v}; last = {p: v[-1] for p, v in pages.items() if v}
    by = defaultdict(list)
    for p in pages: by[strat(p)].append(p)
    turns = []
    for a, b in zip(order, order[1:]):
        if a not in last or b not in first: continue
        xs, ys = by[strat(a)], by[strat(b)]
        if sum(1 for x in xs for y in ys if x != y and abs(pos[x] - pos[y]) > 1) >= 3: turns.append((a, b, xs, ys))
    real = sum(js(last[a], first[b]) for a, b, _, _ in turns) / len(turns); rnd = random.Random(seed); cache = {}; null = []
    for _ in range(reps):
        s = 0
        for _, _, xs, ys in turns:
            while True:
                x, y = rnd.choice(xs), rnd.choice(ys)
                if x != y and abs(pos[x] - pos[y]) > 1: break
            if (x, y) not in cache: cache[(x, y)] = js(last[x], first[y])
            s += cache[(x, y)]
        null.append(s / len(turns))
    return len(turns), real, sum(null) / reps, (1 + sum(v <= real for v in null)) / (reps + 1)

def latin_books(bibles, n_pages=400):
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8"); book = defaultdict(list); seen = []
    for b, seg in re.findall(r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        if b not in book: seen.append(b)
        book[b] += re.findall(r"[a-z]+", html.unescape(seg).lower())
    pages, order = {}, []
    for b in seen:
        ws = book[b]; paras = [Counter(ws[i:i + 40]) for i in range(0, len(ws) - 39, 40)]
        for k in range(0, len(paras) - 4, 5):
            pg = (b, k // 5); pages[pg] = paras[k:k + 5]; order.append(pg)
        if len(order) >= n_pages: break
    return pages, order

def t202(H, bibles):
    print("## T202: page-turn continuity vs pairs of pages with the same section and hand\n\n| Text | Stratum | Turns | JS across the turn | Matched null (mean) | p |\n|---|---|---:|---:|---:|---:|")
    res = {}
    lp, lo = latin_books(bibles); cases = [("Latin Bible pages (control, must pass)", "book", lp, lo, lambda p: p[0])]
    tm = vx.timm(); tp = {i: [Counter(tm[i * 200 + j * 40:i * 200 + (j + 1) * 40]) for j in range(5)] for i in range(len(tm) // 200)}
    cases.append(("Timm generator pages (competing mechanism)", "one", tp, sorted(tp), lambda p: 0))
    for L in "AB":
        pg = defaultdict(list)
        for p, para in paras_with_page(L):
            ws = Counter(w for ln in para for w in ln)
            if sum(ws.values()) >= 20: pg[p].append(ws)
        cases.append((f"Voynich {L}", "section + hand", dict(pg), list(H), lambda p: (H[p].get("I"), H[p].get("H"))))
    for name, st, pages, order, strat in cases:
        n, r, m, p = turn_test(pages, order, strat); res[name] = (n, r, m, p)
        print(f"| {name} | {st} | {n} | {r:.3f} | {m:.3f} | {p:.3f} |")
    print(); return res

def strat_perm(a_items, b_items, reps=2000, seed=3):
    """a_items, b_items: (length, hit). Difference in hit share of a minus b reweighted to a's lengths; permutation within length bins."""
    def diff(A, B): return sum(h for _, h in A) / len(A) - length_matched(B, [l for l, _ in A])
    real = diff(a_items, b_items); bins = defaultdict(list)
    for x in a_items: bins[x[0]].append((x, True))
    for x in b_items: bins[x[0]].append((x, False))
    rnd = random.Random(seed); hits = 0
    for _ in range(reps):
        A, B = [], []
        for items in bins.values():
            na = sum(f for _, f in items); vals = [x for x, _ in items]; rnd.shuffle(vals); A += vals[:na]; B += vals[na:]
        hits += diff(A, B) >= real
    return real, (1 + hits) / (reps + 1)

def o_test(labels, text_types, vocab):
    a = [(len(w), w[1:] in vocab) for w in labels if w.startswith("o") and len(w) > 1]
    b = [(len(w), w[1:] in vocab) for w in text_types if w.startswith("o") and len(w) > 1]
    d, p = strat_perm(a, b); return len(a), sum(h for _, h in a) / len(a), length_matched(b, [l for l, _ in a]), d, p

def t203():
    la = vx.bible("Latin"); v1 = set(la[:40000]); part2 = sorted(set(la[40000:80000])); rnd = random.Random(9)
    pos = ["o" + w for w in rnd.sample([w for w in part2 if not w.startswith("o")], 500)]
    neg = [w for w in part2 if w.startswith("o") and len(w) > 1]; neg = rnd.sample(neg, min(500, len(neg)))
    txt = [w for r in vx.lines() for w in r["words"]]; tv = set(txt); lab = sorted({w for _, w in label_words()})
    cases = [("Latin, o added (positive control)", pos, v1, v1), ("Latin, natural o- words (negative control)", neg, v1, v1),
             ("Voynich labels", lab, tv, tv)]
    print("## T203: are labels text words with an o- added?\n\n| Case | o- types | Known after dropping o | Text o- types, length-matched | Difference | p |\n|---|---:|---:|---:|---:|---:|")
    res = {}
    for name, items, types, vocab in cases:
        n, a, b, d, p = o_test(items, types, vocab); res[name] = (n, a, b, d, p)
        print(f"| {name} | {n} | {a:.1%} | {b:.1%} | {d:+.1%} | {p:.4f} |")
    print(); return res

def pairs(w): return zip(("^",) + w, w + ("$",))

def register(P, keep, reps=200, seed=4, size_match=False):
    P = [[[w for w in ln if keep(w)] for ln in p] for p in P if len(p) >= 3]; n0 = sum(len(p[0]) for p in P); rs = random.Random(seed + 1)
    def dist(ws, ref):
        bl, out = defaultdict(Counter), Counter()
        for w in ws: bl[len(w)].update(pairs(w))
        for l, n in Counter(len(w) for w in ref).items():
            t = sum(bl[l].values())
            for k, v in bl[l].items(): out[k] += n * (l + 1) * v / t
        return out
    def score(pick):
        F = [w for p, k in zip(P, pick) for w in p[k]]
        if size_match and len(F) > n0: F = rs.sample(F, n0)
        R = [w for p, k in zip(P, pick) for i, ln in enumerate(p) if i not in (0, k) for w in ln]
        return js(Counter(x for w in F for x in pairs(w)), dist(R, F))
    real = score([0] * len(P)); rnd = random.Random(seed); null = [score([rnd.randrange(1, len(p)) for p in P]) for _ in range(reps)]
    return len(P), real, sum(null) / reps, (1 + sum(v >= real for v in null)) / (reps + 1)

def t204(dl):
    lat = latin_paras(); api = [w for p in apicius(dl) for w in p]; k = 0; mixed = []
    for p in lat:
        mixed.append([tuple(api[(k + j) % len(api)] for j in range(8))] + p[1:]); k += 8
    cases = [("Latin (negative control, want p >= 0.05)", lat, lambda w: True), ("Latin, Apicius first lines (positive control)", mixed, lambda w: True),
             ("Voynich A, no p/f words", voy_paras("A"), lambda w: not pf(w)), ("Voynich B, no p/f words", voy_paras("B"), lambda w: not pf(w))]
    print("## T204: do first lines have their own glyph pairs?\n\nSize-matched: each null draw's line set is cut to the first lines' word count (first lines keep fewer words once p/f words go).\n")
    print("| Text | Paragraphs | Null | JS first vs later (length-matched) | Null mean | p |\n|---|---:|---|---:|---:|---:|")
    res = {}
    for name, P, keep in cases:
        for sm in (False, True):
            n, r, m, p = register(P, keep, size_match=sm); res[(name, sm)] = (r, m, p)
            print(f"| {name} | {n:,} | {'size-matched' if sm else 'as ruled'} | {r:.4f} | {m:.4f} | {p:.3f} |")
    print(); return res

def zl_fixed_by_language(repo):
    lang, out = {}, {"A": [], "B": []}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in out: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        out[lang[m[1]]].extend(w for w in t.split(".") if re.fullmatch(r"[a-z]+", w))
    return out

def t205(repo, work):
    from t127_129_092 import adjacent
    from t045_separators import coupling
    from t071_stream_cut import within
    import repeat_screen as RS
    print("## T205: recheck after the ligature fix\n\n| Test | Measure | Before | After | Bar | Verdict changes? |\n|---|---|---:|---:|---|---|")
    PL = {L: [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4] for L in "AB"}
    old127 = {"A": 0.39, "B": 0.56}; out = {}
    for L in "AB":
        q = adjacent(PL[L], lambda a, b: a[0][0] == b[0][0])[2]; out[("T127", L)] = q
        print(f"| T127 first-glyph persistence | {L} ratio | {old127[L]:.2f} | {q:.2f} | clef >= 1.3, refuted < 1.1 | {'no' if q < 1.1 else 'YES'} |")
    old = {"A": (0.118, 0.08), "B": (0.226, 0.14)}
    for L in "AB":
        pg = vx.voynich_pages(L); _, e = coupling(pg, vx.glyphs); w = within(pg, vx.glyphs); r = e / w; out[("T071", L)] = (e, r)
        print(f"| T045 edge coupling | {L} excess | +{old[L][0]:.3f} | {e:+.3f} | above languages' 0.029-0.147 band? | {'no' if (old[L][0] > 0.147) == (e > 0.147) else 'YES'} |")
        print(f"| T071 stream cut | {L} R | {old[L][1]:.2f} | {r:.2f} | stream-cut >= 0.79; word-like <= 0.09 | {'no' if (old[L][1] <= 0.09) == (r <= 0.09) and r < 0.79 else 'YES'} |")
    vy = zl_fixed_by_language(repo); ref = {L: RS.ratios(u) for L, u in vy.items()}; oldr = {"A": (1.25, 1.38), "B": (1.24, 1.57)}
    for L in "AB":
        print(f"| T001 repeat screen | {L} lag 1 / lag 2 | {oldr[L][0]:.2f} / {oldr[L][1]:.2f} | {ref[L][0]:.2f} / {ref[L][1]:.2f} | sets the pass bar | - |")
    b1, b2 = 0.85 * min(ref["A"][0], ref["B"][0]), 0.85 * min(ref["A"][1], ref["B"][1])
    rows = list(csv.DictReader(open(work / "repeat_screen_all.tsv"), delimiter="\t"))
    np_ = [r for r in rows if float(r["lag1"]) >= b1 and float(r["lag2"]) >= b2]; op = [r for r in rows if r["pass"] == "True"]
    print(f"| T001 repeat screen | language x scheme pairs passing | {len(op)} of {len(rows)} | {len(np_)} of {len(rows)} | lag 1 >= {b1:.2f}, lag 2 >= {b2:.2f} (was 1.06, 1.17) | {'no' if len(np_) == len(op) else 'YES'} |")
    print("\nPassing pairs now: " + ", ".join(f"{r['language']} {r['scheme']}" for r in np_) + "\n")
    out["T001"] = (ref, b1, b2, len(np_)); return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, work, dl = (Path(a) for a in sys.argv[1:5]); H = headers(repo)
    print(t201()); print(t202(H, bib)); print(t203()); print(t204(dl)); print(t205(repo, work))

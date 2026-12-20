"""Backlog: T093 blind A/B split; T094 labels vs paragraph words; T145 chant staff-line starts;
T146 -am vs -aiin stems; T148 Lord-word profile without the opening feature.
Usage: t093_094_145_146_148.py REPO BIBLES WORK DL"""
import html, math, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t138_141 import paragraphs  # noqa: E402
from t147_lord import profile, cantus_docs, psalms  # noqa: E402
from t153_odd import dioscorides  # noqa: E402

def pc1(rows):
    n, k = len(rows), len(rows[0])
    mu = [sum(r[j] for r in rows) / n for j in range(k)]
    sd = [(sum((r[j] - mu[j]) ** 2 for r in rows) / n) ** .5 or 1 for j in range(k)]
    Z = [[(r[j] - mu[j]) / sd[j] for j in range(k)] for r in rows]
    C = [[sum(z[a] * z[b] for z in Z) / n for b in range(k)] for a in range(k)]
    v = [1.0 + .01 * j for j in range(k)]
    for _ in range(300):
        w = [sum(C[a][b] * v[b] for b in range(k)) for a in range(k)]; s = sum(x * x for x in w) ** .5; v = [x / s for x in w]
    return [sum(z[j] * v[j] for j in range(k)) for z in Z]

def gmm2(x):
    xs = sorted(x); m = [xs[len(xs) // 4], xs[3 * len(xs) // 4]]; s = [1.0, 1.0]; p = [.5, .5]
    for _ in range(500):
        r = []
        for v in x:
            a = [p[i] / s[i] * math.exp(-.5 * ((v - m[i]) / s[i]) ** 2) for i in (0, 1)]; t = sum(a) or 1e-300
            r.append(a[0] / t)
        for i, w in ((0, r), (1, [1 - q for q in r])):
            W = sum(w) or 1e-9; m[i] = sum(q * v for q, v in zip(w, x)) / W
            s[i] = max((sum(q * (v - m[i]) ** 2 for q, v in zip(w, x)) / W) ** .5, 1e-3); p[i] = W / len(x)
    return 2 ** .5 * abs(m[0] - m[1]) / (s[0] ** 2 + s[1] ** 2) ** .5, [q > .5 for q in r]

def split(pages, labels):
    top = [w for w, _ in Counter(w for p in pages for w in p).most_common(50)]
    rows = [[Counter(p)[w] / len(p) for w in top] for p in pages]
    D, cl = gmm2(pc1(rows)); agree = sum(c == (l == labels[0]) for c, l in zip(cl, labels)) / len(labels)
    return D, max(agree, 1 - agree)

def t093():
    print("## T093: A/B split from PCA with no markers chosen\n\n| Pages | Count | Ashman's D | Clusters match labels |\n|---|---:|---:|---:|")
    la, it = vx.bible("Latin"), vx.bible("Italian")
    pg = lambda ws, k: [ws[i * 300:(i + 1) * 300] for i in range(k)]
    mix = pg(la[:60000], 100) + pg(it[:60000], 100); D, ag = split(mix, ["L"] * 100 + ["I"] * 100)
    print(f"| Latin + Italian (control, must split) | 200 | {D:.2f} | {ag:.0%} |"); ok = D > 2 and ag >= .9
    h = len(la) // 2; st = h // 100
    one = [la[i:i + 300] for i in range(0, h, st)][:100] + [la[i:i + 300] for i in range(h, 2 * h, st)][:100]
    D2, ag2 = split(one, ["1"] * 100 + ["2"] * 100); ok = ok and D2 < 2
    print(f"| Latin, two halves of the Bible (control, must not split) | 200 | {D2:.2f} | {ag2:.0%} |")
    by = defaultdict(list); lang = {}
    for r in vx.lines():
        if r["lang"] in ("A", "B"): by[r["page"]] += r["words"]; lang[r["page"]] = r["lang"]
    ps = [p for p in by if len(by[p]) >= 50]
    D3, ag3 = split([by[p] for p in ps], [lang[p] for p in ps])
    print(f"| Voynich pages | {len(ps)} | {D3:.2f} | {ag3:.0%} |\n\nControls {'pass' if ok else 'FAIL'}.\n")
    return ok, D3, ag3, D, ag, D2, len(ps)

def label_words():
    out = []
    for raw in open(vx.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?L\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        out += [(m[1], w) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    return out

BANDS = ((1, 1), (2, 3), (4, 9), (10, 10**9))

def dispersion(docs, special):
    cnt, pages = Counter(), defaultdict(set)
    for i, d in enumerate(docs):
        for w in d: cnt[w] += 1; pages[w].add(i)
    rows = []
    for lo, hi in BANDS:
        s = [w for w in cnt if lo <= cnt[w] <= hi and w in special]; o = [w for w in cnt if lo <= cnt[w] <= hi and w not in special]
        f = lambda ws: sum(len(pages[w]) >= 2 for w in ws) / len(ws) if ws else float("nan")
        rows.append((f"{lo}" if lo == hi else f"{lo}-{hi}" if hi < 10**9 else f"{lo}+", len(s), f(s), len(o), f(o)))
    return rows

def t094(dl):
    print("## T094: are label words concentrated like names?\n\nShare of word types found on >= 2 pages (chapters), by count in the running text.\n")
    print("| Text | Count band | Label types | On >= 2 pages | Other types | On >= 2 pages |\n|---|---|---:|---:|---:|---:|")
    ch = dioscorides(dl); res = {}
    for name, docs, special in (("Dioscorides, chapter titles as labels (control)", ch, {c[0] for c in ch}),
                                ("Voynich", None, None)):
        if docs is None:
            by = defaultdict(list)
            for r in vx.lines(): by[r["page"]] += r["words"]
            docs = list(by.values()); special = {w for _, w in label_words()}
        rows = dispersion(docs, special); k = 0
        for b, ns, fs, no, fo in rows:
            print(f"| {name} | {b} | {ns:,} | {fs:.1%} | {no:,} | {fo:.1%} |"); k += (fo - fs) >= .10
        res[name] = k
    ok = res["Dioscorides, chapter titles as labels (control)"] >= 3
    print(f"\nBands where labels are >= 10 points lower: control {res['Dioscorides, chapter titles as labels (control)']}, "
          f"Voynich {res['Voynich']}. Control {'passes' if ok else 'FAILS'}.\n")
    return ok, res

def avoid(pl, reps=200, seed=7):
    def rate(p):
        h = t = 0
        for ls in p:
            for a, b in zip(ls, ls[1:]): t += 1; h += a[0][0] == b[0][0]
        return h / t
    real = rate(pl); rnd = random.Random(seed); sh = [rate([rnd.sample(ls, len(ls)) for ls in pl]) for _ in range(reps)]
    m = sum(sh) / reps
    return real, m, real / m, (1 + sum(s <= real for s in sh)) / (reps + 1)

def t145():
    rows = mx.load(); rnd = random.Random(3); rows = rnd.sample(rows, min(20000, len(rows)))
    PL = []
    for p in mx.chant_text(rows):
        ls = mx.lines([p], breaks=("sys", "page")); ls = [l for l in ls if l and l[0]]
        if len(ls) >= 4: PL.append(ls)
    r, m, q, p = avoid(PL)
    print(f"## T145: chant staff lines starting on the previous staff line's first note\n\n| Text | Chants | Real | Shuffled | Ratio | p (avoidance) |\n|---|---:|---:|---:|---:|---:|\n| Cantus staff lines | {len(PL):,} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
    for L in "AB":
        VL = [ls for ls in (mx.lines([pg]) for pg in mx.voynich_text(L)) if len(ls) >= 4]
        r2, m2, q2, p2 = avoid(VL); print(f"| Voynich {L} lines (reference) | {len(VL)} | {r2:.1%} | {m2:.1%} | {q2:.2f} | {p2:.3f} |")
    print()
    return q, p, len(PL)

def t146():
    Z = [r for r in zl_lines(vx.REPO) if r[0] == "B"]; words = Counter(); pend, mid = set(), set()
    for _, _, ws, st, en in Z:
        s = ["".join(w) for w in ws]; words.update(s); mid.update(s[:-1])
        if en: pend.add(s[-1])
    final = ["".join(ws[-1]) for _, _, ws, _, _ in Z]
    def share(ends):
        stems = {w[:-len(e)] for w in final for e in ends if w.endswith(e) and len(w) > len(e)}
        hit = {s for s in stems if any(s + x in pend or s + x in mid for x in ("aiin", "ain"))}
        return len(hit), len(stems)
    a, n = share(("am",)); b, m = share(("ol", "or"))
    print(f"## T146: do line-final -am stems also take -aiin/-ain?\n\n| Line-final ending | Stems | Stem also seen with -aiin/-ain | Share |\n|---|---:|---:|---:|\n| -am | {n} | {a} | {a / n:.1%} |\n| -ol, -or (baseline) | {m} | {b} | {b / m:.1%} |\n")
    return a / n, b / m, n, m

def gospels(bibles):
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8"); ch = {}
    for b, c, seg in re.findall(r"""<seg id=['"]b\.(MAT|MRK|LUK|JHN)\.(\d+)\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        ch.setdefault((b, c), []).extend(re.findall(r"[a-z]+", html.unescape(seg).lower().replace("j", "i").replace("v", "u")))
    return list(ch.values())

def near(prof, target, ix=(0, 1, 3), n=5):
    d = {w: sum(abs(v[i] - target[i]) for i in ix) for w, v in prof.items()}
    return sorted(d.items(), key=lambda x: x[1])[:n], d

def t148(bibles, dl):
    cd = cantus_docs(dl); h = len(cd) // 2; tp, traw = profile(cd[:h])
    key = max((w for w in tp if w.startswith("domin")), key=lambda w: traw[w][0]); target = tp[key]
    print(f"## T148: Lord-word profile without the opening feature (target {key})\n\n| Text | Rank of first domin- form | Best word | Best distance |\n|---|---:|---|---:|")
    ranks = {}
    for name, docs in (("Cantus held-out half", cd[h:]), ("Latin Psalms", psalms(bibles)), ("Vulgate Gospels", gospels(bibles))):
        p, _ = profile(docs); top, d = near(p, target)
        rk = 1 + [w for w, _ in sorted(d.items(), key=lambda x: x[1])].index(next(w for w, _ in sorted(d.items(), key=lambda x: x[1]) if w.startswith("domin")))
        ranks[name] = rk; print(f"| {name} (control) | {rk} | {top[0][0]} | {top[0][1]:.3f} |")
    ok = all(r <= 3 for r in ranks.values()); out = {}
    if ok:
        Z = zl_lines(vx.REPO)
        for L in "AB":
            docs = [[tuple(w) for w in sum(par, [])] for par in paragraphs(Z, L)]; p, _ = profile([d for d in docs if d])
            top, _ = near(p, target); out[L] = top; print(f"| Voynich {L} | | {''.join(top[0][0])} | {top[0][1]:.3f} |")
        tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; p, _ = profile([tm[i:i + 60] for i in range(0, len(tm), 60)])
        top, _ = near(p, target); out["Timm"] = top; print(f"| Timm generator | | {''.join(top[0][0])} | {top[0][1]:.3f} |")
    print(f"\nControls {'pass' if ok else 'FAIL: Voynich not ranked'}.\n")
    return ok, ranks, out

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); mx.setup(sys.argv[1], sys.argv[4]); bib, dl = Path(sys.argv[2]), Path(sys.argv[4])
    print(t093()); print(t094(dl)); print(t146()); print(t148(bib, dl)); print(t145())

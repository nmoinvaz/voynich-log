"""T138 paragraph-closing endings; T139 line-start avoidance in verse and sung texts; T140 psalm verses
as lines; T141 finalis per paragraph. Usage: t138_141.py REPO BIBLES WORK DL"""
import html, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import repeat_screen as rs  # noqa: E402
from t101_104 import edge_info  # noqa: E402
from t106_verse import dante, verse_pages  # noqa: E402
from t117_122 import verses  # noqa: E402
from t127_129_092 import fisher_greater  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

def paragraphs(Z, L):
    out, cur = [], []
    for lg, pg, w, st, en in Z:
        if lg != L: continue
        if st or (cur and cur[-1][0] != pg): out.append(cur); cur = []
        cur.append((pg, w))
    return [[w for _, w in p] for p in out + [cur] if p]

def same_start(pl, reps=200, seed=2):
    def rate(p):
        h = t = 0
        for ls in p:
            for a, b in zip(ls, ls[1:]): t += 1; h += a[0][0] == b[0][0]
        return h / t
    real = rate(pl); rnd = random.Random(seed); sh = [rate([rnd.sample(ls, len(ls)) for ls in pl]) for _ in range(reps)]
    m = sum(sh) / reps
    return real, m, real / m, (1 + sum(s <= real for s in sh)) / (reps + 1)

def psalms(name):
    raw = (rs.BIBLES / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for sid, seg in re.findall(r"""<seg id=['"]b\.PSA\.([^'"]*)['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        t = unicodedata.normalize("NFD", html.unescape(seg).lower())
        w = [tuple(c for c in x if unicodedata.category(c)[0] == "L") for x in re.findall(r"[^\W\d_]+", t)]
        w = [x for x in w if x]
        if 3 <= len(w) <= 25: out.append(w)
    return out

def finalis(units, reps=1000, seed=6):
    """units: list of lists of last symbols per line/phrase; last one is the closing one."""
    rows = []
    for u in units:
        if len(u) < 4: continue
        c = Counter(u[:-1]); top = max(c.values()); mode = min(k for k, v in c.items() if v == top)
        rows.append((u[-1], mode))
    real = sum(a == b for a, b in rows) / len(rows); fins = [a for a, _ in rows]; rnd = random.Random(seed); sh = []
    for _ in range(reps):
        rnd.shuffle(fins); sh.append(sum(a == b for a, (_, b) in zip(fins, rows)) / len(rows))
    m = sum(sh) / reps
    return len(rows), real, m, real / m, (1 + sum(s >= real for s in sh)) / (reps + 1)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); repo = Path(sys.argv[1]); Z = zl_lines(repo)
    print("## T138: endings of paragraph-final words vs other line-final words\n\n| Language | Ending | Paragraph-final | Share | Other line ends | Share | Ratio | p | p x endings |\n|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for L in "AB":
        fin = [tuple(w[-1][-2:]) for lg, _, w, _, en in Z if lg == L and en]; oth = [tuple(w[-1][-2:]) for lg, _, w, _, en in Z if lg == L and not en]
        cf, co = Counter(fin), Counter(oth); tested = [e for e, v in cf.items() if v >= 20]
        for e in sorted(tested, key=lambda e: -cf[e]):
            a, c = cf[e], co[e]; p = fisher_greater(a, len(fin) - a, c, len(oth) - c); q = a / len(fin) / max(c / len(oth), 1e-9)
            print(f"| {L} | -{''.join(e)} | {a} | {a / len(fin):.1%} | {c} | {c / len(oth):.1%} | {q:.2f} | {p:.2g} | {min(1, p * len(tested)):.2g} |")
    print("\n## T139: adjacent lines with the same first symbol, controls\n\n| Text | Real | Shuffled | Ratio | Lower-tail p |\n|---|---:|---:|---:|---:|")
    rows = [l.rstrip("\n").split("\t") for l in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")][1:]
    mac = {}
    for r in rows:
        w = [tuple(x) for x in re.findall(r"[a-z]+", r[-1].lower().replace("j", "i").replace("v", "u"))]
        if w: mac.setdefault(r[0], []).append(w)
    dn = dante(dl); lv = verses("Latin")
    ch = mx.sample(mx.load(), words=60000)
    chp = [ls for ls in (mx.lines([p], ("bar", "gap")) for p in mx.chant_text(ch)) if len(ls) >= 4]
    sets = {"Dante": [dn[i:i + 30] for i in range(0, len(dn), 30)], "Macer": [v for v in mac.values() if len(v) >= 4],
            "Latin Bible verses": [lv[i:i + 30] for i in range(0, len(lv), 30)], "Chant phrases (first note)": chp}
    for L in "AB": sets[f"Voynich {L}"] = [ls for ls in (mx.lines([p]) for p in mx.voynich_text(L)) if len(ls) >= 4]
    for n, pl in sets.items():
        r, m, q, p = same_start(pl); print(f"| {n} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
    print("\n## T140: psalm verses, one per line\n\n| Text | Verses | First info | Last info | Kept across lines | Same words, 8-word cuts |\n|---|---:|---:|---:|---:|---:|")
    for name in ("Latin", "Hebrew"):
        vs = psalms(name); pg = verse_pages(vs); f, l = edge_info(mx.lines(pg)); k, _ = mx.retention(pg, {"line"})
        kc, _ = mx.retention(mx.cut_text([w for v in vs for w in v]), {"line"})
        print(f"| {name} Psalms | {len(vs):,} | {f:.1%} | {l:.1%} | {k:.0%} | {kc:.0%} |")
    print("\n## T141: paragraph's last glyph vs the modal last glyph of its other lines\n\n| Text | Units | Match | Re-paired | Ratio | p |\n|---|---:|---:|---:|---:|---:|")
    cu = [[u[-1][-1] for u in ph] for ph in (mx.lines([p], ("bar", "gap")) for p in mx.chant_text(mx.sample(mx.load(), words=200000)))]
    n, r, m, q, p = finalis(cu); print(f"| Chant: last note vs modal phrase-final note (control) | {n:,} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")
    for L in "AB":
        n, r, m, q, p = finalis([[l[-1][-1] for l in par] for par in paragraphs(Z, L)])
        print(f"| Voynich {L} paragraphs | {n:,} | {r:.1%} | {m:.1%} | {q:.2f} | {p:.3f} |")

"""T147 (exploratory): Voynich word types whose profile matches Latin domin- in chant lyrics.
Usage: t147_lord.py REPO BIBLES WORK DL"""
import csv, html, random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs  # noqa: E402
import vx  # noqa: E402
from t138_141 import paragraphs  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

FEATS = ("frequency", "dispersion", "opening", "family")

def profile(docs, minc=20):
    c, df, ini = Counter(), Counter(), Counter(); N = 0
    for d in docs:
        c.update(d); df.update(set(d)); ini[d[0]] += 1; N += len(d)
    D = len(docs); stem = lambda w: w[:-2] if len(w) >= 5 else w[:-1]
    fam = Counter(stem(w) for w, v in c.items() if v >= 5)
    raw = {}
    for w, v in c.items():
        if v < minc: continue
        p = v / N; exp = sum(1 - (1 - p) ** len(d) for d in docs)
        raw[w] = (v, df[w] / exp, (ini[w] / D) / p, fam[stem(w)] - 1)
    out = {}
    for k in range(4):  # percentiles among types
        order = sorted(raw, key=lambda w: raw[w][k])
        for i, w in enumerate(order): out.setdefault(w, [0] * 4)[k] = i / (len(order) - 1)
    return out, raw

def nearest(prof, target, n=5):
    d = {w: sum(abs(a - b) for a, b in zip(v, target)) for w, v in prof.items()}
    return sorted(d.items(), key=lambda x: x[1])[:n], d

def cantus_docs(dl):
    csv.field_size_limit(10**8); docs = []
    for r in csv.DictReader(open(dl / "cantus/csv/chant.csv", encoding="utf-8")):
        w = re.findall(r"[a-z]+", r["full_text"].lower().replace("j", "i").replace("v", "u"))
        if len(w) >= 8: docs.append(tuple(w))
    docs = sorted(set(docs)); random.Random(1).shuffle(docs)
    return [list(d) for d in docs]

def psalms(bibles):
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8"); ch = {}
    for c, seg in re.findall(r"""<seg id=['"]b\.PSA\.(\d+)\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        ch.setdefault(c, []).extend(re.findall(r"[a-z]+", html.unescape(seg).lower().replace("j", "i").replace("v", "u")))
    return list(ch.values())

def show(name, prof, raw, target, isdom=lambda w: False):
    top, d = nearest(prof, target)
    rank = min((i for i, (w, _) in enumerate(sorted(d.items(), key=lambda x: x[1])) if isdom(w)), default=None)
    print(f"\n**{name}** ({len(prof)} types >= 20 tokens)" + ("" if rank is None else f"; first domin- form at rank {rank + 1}"))
    print("\n| Rank | Word | Distance | Tokens | Dispersion | Opening ratio | Family |\n|---:|---|---:|---:|---:|---:|---:|")
    for i, (w, dist) in enumerate(top):
        v, dsp, op, fm = raw[w]; ww = w if isinstance(w, str) else "".join(w)
        print(f"| {i + 1} | {ww} | {dist:.3f} | {v:,} | {dsp:.2f} | {op:.2f} | {fm} |")
    return top[0][1], rank

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4])
    cd = cantus_docs(dl); half = len(cd) // 2
    tp, traw = profile(cd[:half]); dom = [w for w in tp if w.startswith("domin")]
    key = max(dom, key=lambda w: traw[w][0]); target = tp[key]
    print(f"Target: Cantus lyrics, training half ({half:,} chants). Commonest domin- form: {key}\n")
    print("| Form | Tokens | Frequency pct | Dispersion pct | Opening pct | Family pct |\n|---|---:|---:|---:|---:|---:|")
    for w in sorted(dom, key=lambda w: -traw[w][0]):
        print(f"| {w} | {traw[w][0]:,} | " + " | ".join(f"{x:.2f}" for x in tp[w]) + " |")
    isdom = lambda w: isinstance(w, str) and w.startswith("domin")
    res = {}
    p2, r2 = profile(cd[half:]); res["Cantus held-out half (control)"] = show("Cantus held-out half (control)", p2, r2, target, isdom)
    p3, r3 = profile(psalms(Path(sys.argv[2]))); res["Latin Psalms (control)"] = show("Latin Psalms (control)", p3, r3, target, isdom)
    Z = zl_lines(Path(sys.argv[1]))
    for L in "AB":
        docs = [[tuple(g for x in [w] for g in x) for w in sum(par, [])] for par in paragraphs(Z, L)]
        docs = [[tuple(w) for w in d] for d in docs if d]
        p, r = profile(docs); res[f"Voynich {L}"] = show(f"Voynich {L} (paragraphs)", p, r, target)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; tdocs = [tm[i:i + 60] for i in range(0, len(tm), 60)]
    p, r = profile(tdocs); res["Timm"] = show("Timm generator (60-word pseudo-paragraphs)", p, r, target)
    print("\n| Text | Best distance | Lead bar (0.7x Timm) |\n|---|---:|---:|")
    for n, (b, _) in res.items(): print(f"| {n} | {b:.3f} | {0.7 * res['Timm'][0]:.3f} |")

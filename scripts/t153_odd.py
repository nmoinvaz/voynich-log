"""T153: are the odd spellings names (cribs) or transcription noise?
Usage: t153_odd.py REPO BIBLES WORK DL DATA.json"""
import json, math, re, sys, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t127_129_092 import fisher_greater  # noqa: E402

LINE = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")

def raw_words(path):
    """locus -> list of (clean word, flags) built the way zl_lines builds its words."""
    out = {}
    for raw in open(path, encoding="utf-8"):
        m = LINE.match(raw)
        if not m: continue
        t = re.sub(r"<[^>]*>", lambda x: "." if x[0] == "<->" else "", m[4])
        parts = re.split(r"([.,])", t); ws = []
        for i in range(0, len(parts), 2):
            p = parts[i]; left = parts[i - 1] if i else ""; right = parts[i + 1] if i + 1 < len(parts) else ""
            c = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", p))
            if not re.fullmatch(r"[a-z]+", c): continue
            fl = set()
            if "[" in p: fl.add("alternative reading")
            if "{" in p: fl.add("ligature")
            if "@" in p or "?" in p: fl.add("rare glyph code")
            if "," in (left, right): fl.add("uncertain space next to it")
            ws.append((c, fl))
        out[(m[1], m[2])] = ws
    return out

def odd_scores(words):
    big, un = Counter(), Counter()
    for w in words:
        g = ("^",) + tuple(w) + ("$",); big.update(zip(g, g[1:])); un.update(g[:-1])
    V = len({x for w in words for x in w}) + 2
    def s(w):
        g = ("^",) + tuple(w) + ("$",)
        return sum(-math.log2((big[(a, b)] + .5) / (un[a] + .5 * V)) for a, b in zip(g, g[1:])) / (len(g) - 1)
    return s

def dioscorides(dl):
    raw = (dl / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    chs = re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)[2:]  # drop header and preface
    out = []
    for ch in chs:
        t = re.sub(r"<[^>]*>", " ", ch)
        t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
        ws = re.findall(r"[α-ως]+", t)
        if len(ws) > 5: out.append(ws)
    return out

def table(name, toks):
    """toks: (word, is_title, flags). Odd = top 5% by score within the text."""
    cut = sorted(t[3] for t in toks)[int(.95 * len(toks))]
    cnt = Counter(t[0] for t in toks); rows = []
    for title in (True, False):
        sel = [t for t in toks if t[1] == title]
        rows.append((sum(t[3] >= cut for t in sel), len(sel), sum(cnt[t[0]] == 1 for t in sel)))
    (ot, nt, ht), (oo, no, ho) = rows
    p = fisher_greater(ot, nt - ot, oo, no - oo)
    print(f"| {name} | {nt:,} | {ot / nt:.1%} | {oo / no:.1%} | {ht / nt:.1%} | {ho / no:.1%} | {p:.2g} |")
    return p

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); dl = Path(sys.argv[4])
    D = json.load(open(sys.argv[5]))
    ZL = raw_words(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = raw_words(repo / "voynich_20261028/data/IT2a-n.txt")
    toks, bad = [], 0  # (word, folio, line index, word index, class, odd, flags, section)
    for f in D["folios"]:
        loci = sorted([k for k in ZL if k[0] == f["f"] and ZL[k]], key=lambda k: int(k[1]))
        if len(loci) != len(f["lines"]): bad += 1; continue
        for li, (k, ln) in enumerate(zip(loci, f["lines"])):
            zw = ZL[k]; iw = IT.get(k)
            if [w for w, _ in zw] != [t[0] for t in ln]: bad += 1; continue
            for wi, (t, (w, fl)) in enumerate(zip(ln, zw)):
                fl = set(fl)
                if iw is None or len(iw) != len(zw): fl.add("IT splits the line differently")
                elif iw[wi][0] != w: fl.add("IT reads it differently")
                toks.append((w, f["f"], li, wi, t[1], t[5], fl, f["sec"], f["lang"]))
    cut = sorted(t[5] for t in toks)[int(.95 * len(toks))]
    odd = [t for t in toks if t[5] >= cut]; rest = [t for t in toks if t[5] < cut]
    print(f"Matched {len(toks):,} of {sum(f['n'] for f in D['folios']):,} words to their raw ZL and IT lines "
          f"({bad} lines skipped). Odd = top 5% by bits per glyph (>= {cut:+.2f}).\n")
    print("## 1. How much of the odd list is transcription trouble?\n")
    print("| Flag | Odd words | Other words |\n|---|---:|---:|")
    names = ["alternative reading", "ligature", "rare glyph code", "uncertain space next to it",
             "IT reads it differently", "IT splits the line differently"]
    for n in names:
        print(f"| {n} | {sum(n in t[6] for t in odd) / len(odd):.1%} | {sum(n in t[6] for t in rest) / len(rest):.1%} |")
    fo, fr = sum(bool(t[6]) for t in odd) / len(odd), sum(bool(t[6]) for t in rest) / len(rest)
    print(f"| any flag | **{fo:.1%}** | {fr:.1%} |\n")
    clean = [t for t in toks if not t[6]]
    print("## 2. Do clean odd words sit where a name would?\n")
    print("Title word = first word of a herbal page (Voynich) or of a chapter (Dioscorides, the plant's name). "
          "Odd = top 5% within the text; hapax = the word occurs once.\n")
    print("| Text | Title words | Odd at title | Odd elsewhere | Hapax at title | Hapax elsewhere | p (odd enriched) |\n|---|---:|---:|---:|---:|---:|---:|")
    chs = dioscorides(dl); s = odd_scores([w for c in chs for w in c])
    dt = [(w, i == 0, set(), s(w)) for c in chs for i, w in enumerate(c)]
    pc = table("Dioscorides (control)", dt)
    for sec in ("Herbal",):
        for L in ("A", "B", None):
            sel = [t for t in clean if t[7] == sec and (L is None or t[8] == L)]
            first = {}
            for t in sel:
                first.setdefault(t[1], (t[2], t[3]))
            pv = table(f"Voynich {sec}{'' if L is None else ' ' + L}, clean words",
                       [(t[0], (t[2], t[3]) == first[t[1]] and t[2] == 0 and t[3] == 0, t[6], t[5]) for t in sel])
    print(f"\nControl {'passes' if pc < .01 else 'FAILS: abstain on part 2'}.\n")
    print("## 3. The clean odd words at herbal title positions\n")
    tl = sorted({(t[1], t[0], round(t[5], 2)) for t in clean if t[7] == "Herbal" and t[2] == 0 and t[3] == 0 and t[5] >= cut},
                key=lambda x: (int(re.match(r"f(\d+)", x[0])[1]), x[0]))
    print(", ".join(f"{f} {w} ({o:+.2f})" for f, w, o in tl) or "none")
    print("\n## 4. The oddest clean words anywhere\n")
    cc = Counter(t[0] for t in clean)
    top = sorted({(t[0], t[1], t[2] + 1, CLS) for t in clean for CLS in [t[4]] if t[5] >= cut}, key=lambda x: -next(t[5] for t in clean if t[0] == x[0]))[:30]
    print("| Word | Folio.line | Place | Times in text |\n|---|---|---|---:|")
    for w, f, ln, c in top:
        print(f"| {w} | {f}.{ln} | {c} | {cc[w]} |")

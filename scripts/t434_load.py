"""T434 shared loaders: Voynich paragraph lines with layout flags, and the comparison word streams.

vlines(repo, variant) -> list of dicts in file order, one per paragraph (P-type) line:
  page, num, lang (A/B), quire, hand, ltype (P0, P1, Pb, ...), loc (locator char), words (EVA strings),
  clean (every token plain a-z after resolving [a:b] to a and dropping comments), gap (a <-> drawing gap),
  pstart, pend (paragraph start / end marks).
Uncertain spaces (,) count as spaces, as in t328_gap_junction.lines.
"""
import html, re
from pathlib import Path

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)")
HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")


def vlines(repo, variant):
    meta, out = {}, []
    for raw in open(Path(repo) / "voynich_20261028/data" / FILES[variant], encoding="utf-8"):
        h = HEAD.match(raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = LOCUS.match(raw)
        if not m: continue
        pg = m[1]; md = meta.get(pg, {})
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5])
        gap = "<->" in t; t = t.replace("<->", ".GAP.")
        pstart, pend = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        toks, gapb, g = [], [], False
        for x in t.split("."):
            if x == "GAP": g = True
            elif x: toks.append(x); gapb.append(g and len(toks) > 1); g = False
        words = [x for x in toks if re.fullmatch(r"[a-z]+", x)]
        if not words: continue
        out.append(dict(page=pg, num=int(m[2]), lang=md.get("L"), quire=md.get("Q"), hand=md.get("H"), ill=md.get("I"),
                        ltype=m[4], loc=m[3], words=words, clean=len(words) == len(toks), gap=gap, pstart=pstart, pend=pend,
                        toks=toks, gapb=gapb))
    return out


def vlabels(repo, variant):
    """Label loci (L-type) as dicts: page, ltype (La, Lc, ...), words (clean EVA tokens only)."""
    meta, out = {}, []
    for raw in open(Path(repo) / "voynich_20261028/data" / FILES[variant], encoding="utf-8"):
        h = HEAD.match(raw)
        if h: meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])); continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(L\w?)>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[5]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t); t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if words: out.append(dict(page=m[1], ltype=m[4], lang=meta.get(m[1], {}).get("L"), words=words))
    return out


def width(words):
    """Line length in EVA characters, one unit per space."""
    return sum(len(w) for w in words) + len(words) - 1


def naibbe_words(repo):
    p = Path(repo) / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    return [w for l in open(p) if not l.startswith("#") for w in l.split() if w.isalpha()]


def naibbe_lines(repo):
    p = Path(repo) / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    return [[w for w in l.split() if w.isalpha()] for l in open(p) if not l.startswith("#")]


def timm_lines(repo):
    p = Path(repo) / "voynich_phase6/data/timm_generated_text.txt"
    return [[w for w in l.split() if w.isalpha()] for l in open(p) if not l.startswith("#")]


def timm_words(repo): return [w for l in timm_lines(repo) for w in l]


def bible_words(bibles, name):
    raw = (Path(bibles) / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
    return out

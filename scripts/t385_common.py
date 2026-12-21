"""T385 shared loaders: paragraphs and labels with page headers ($I section, $L language, $H hand) from either transcription.
paragraphs(path) -> list of dict(page, sec, lang, hand, lines=[[word tuple of glyphs]]).  labels(path) -> list of (page, sec, lang, locus type, word)."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

DATA = "voynich_20261028/data"
TRANS = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}


def headers(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out


def _clean(t):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
    return re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")


def paragraphs(path):
    H = headers(path); out = []; last = None
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        pg = m[1]; start = "<%>" in m[4] or m[3] == "@"
        ws = [tuple(vx.glyphs(x)) for x in _clean(m[4]).split(".") if re.fullmatch(r"[a-z]+", x)]
        if not ws: continue
        h = H.get(pg, {})
        if start or not out or last != pg:
            out.append(dict(page=pg, sec=h.get("I"), lang=h.get("L"), hand=h.get("H"), quire=h.get("Q"), lines=[]))
        out[-1]["lines"].append(ws); last = pg
    return out


def labels(path):
    H = headers(path); out = []
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(L\w?)>\s*(.*)", raw)
        if not m: continue
        h = H.get(m[1], {})
        for x in _clean(m[3]).split("."):
            if re.fullmatch(r"[a-z]+", x): out.append((m[1], h.get("I"), h.get("L"), m[2], tuple(vx.glyphs(x))))
    return out


def path_of(repo, name): return Path(repo) / DATA / TRANS[name]


def g(w): return "".join(w)

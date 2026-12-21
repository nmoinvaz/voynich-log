"""T414 loaders: the t130_133.zl_lines and anomaly_map.headers formats from ZL or IT2a, with uncertain spaces (,) as breaks or joined.
use(variant) swaps them into every loaded module that holds the original functions, so the old scripts' core functions run unchanged.
Variants: ZL (as before), ZL-join (',' removed, sides joined), IT2a."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t130_133  # noqa: E402
import anomaly_map  # noqa: E402

FILES = {"ZL": "ZL3b-n.txt", "ZL-join": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
ORIG = {"zl_lines": t130_133.zl_lines, "headers": anomaly_map.headers, "lines": vx.lines}
INSTALLED = {k: {v} for k, v in ORIG.items()}
CURRENT = "ZL"


def path(repo, variant): return Path(repo) / "voynich_20261028/data" / FILES[variant]


def lines_any(repo, variant):
    """t130_133.zl_lines on the variant's file: (lang, page, glyph-word list, paragraph_start, paragraph_end)."""
    lang, out, sep = {}, [], "" if variant == "ZL-join" else "."
    for raw in open(path(repo, variant), encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", sep)
        w = [vx.glyphs(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((lang.get(m[1]), m[1], w, start, end))
    return out


def headers_any(repo, variant):
    out = {}
    for raw in open(path(repo, variant), encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h: out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out


def vx_lines_any(variant):
    """vx.lines format from the variant: dicts with page, line, lang, words (strings)."""
    lang, out, sep = {}, [], "" if variant == "ZL-join" else "."
    for raw in open(path(vx.REPO, variant), encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", sep)
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words: out.append({"page": m[1], "line": int(m[2]), "lang": lang.get(m[1]), "words": words})
    return out


def use(variant):
    """Point every loaded module's zl_lines / headers / vx.lines at the variant (ZL restores the originals)."""
    global CURRENT
    CURRENT = variant
    new = {"zl_lines": ORIG["zl_lines"] if variant == "ZL" else (lambda repo, v=variant: lines_any(repo, v)),
           "headers": ORIG["headers"] if variant == "ZL" else (lambda repo, v=variant: headers_any(repo, v)),
           "lines": ORIG["lines"] if variant == "ZL" else (lambda v=variant: vx_lines_any(v))}
    for k, f in new.items(): INSTALLED[k].add(f)
    for mod in list(sys.modules.values()):
        for k, f in new.items():
            cur = getattr(mod, k, None)
            if cur is not None and any(cur is g for g in INSTALLED[k]):
                setattr(mod, k, f)


def quires(repo, variant="ZL"):
    """page -> quire ($Q)."""
    return {p: h.get("Q") for p, h in headers_any(repo, variant).items()}

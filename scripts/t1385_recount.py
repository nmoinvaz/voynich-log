"""Stdlib recount of T189: JS divergence of neighboring paragraphs against cross-page pairs.

usage: t1385_recount.py DL OUT [--set key=value ...]
"""
import ctypes
import hashlib
import json
import math
import os
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter

OPTS = {
    "gap": "mixed",        # mixed: <-> splits, <~> joins | split | join: both
    "braces": "keep",      # keep | delete: {..}
    "pairs": "kept",       # kept joins neighbors after short ones are removed | adjacent
    "pages": "rv",         # rv: f<n>r/v pages only | all: fRos too
    "para": "start",       # start: opens at <%>, an @ locus or a new page | marks: <%> to <$>
    "per_draw": "500",     # pairs in each random draw
    "latin_page": "5",     # paragraphs per Latin page
    "latin_pars": "1500",
}


def low_priority():
    if os.name != "nt":
        os.nice(10)
        return
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
        raise OSError("SetPriorityClass failed")


def words_of(text, opts):
    text = re.sub(r"<!.*?>", "", text)
    if opts["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = text.replace("<->", "" if opts["gap"] == "join" else ".")
    text = text.replace("<~>", "." if opts["gap"] == "split" else "")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]


def voynich(path, opts):
    """Paragraphs as (language, page, words) in file order."""
    name = r"f\d+[rv]\d?" if opts["pages"] == "rv" else r"f[^.>]+"
    pars, lang, open_par, last = [], {}, None, {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            head = re.match(rf"<({name})>\s+<!(.*)>", line)
            if head:
                m = re.search(r"\$L=(\w)", head.group(2))
                lang[head.group(1)] = m.group(1) if m else None
                continue
            loc = re.match(rf"<({name})\.\d+,([^>]?)P\w?>\s*(.*)", line)
            if not loc:
                continue
            page, mark, text = loc.groups()
            code, words = lang.get(page), words_of(text, opts)
            if opts["para"] == "marks":
                if "<%>" in text or (open_par is not None and open_par[1] != page):
                    open_par = None
                if "<%>" in text:
                    open_par = (code, page, [])
                    pars.append(open_par)
                if open_par is not None:
                    open_par[2].extend(words)
                    if "<$>" in text:
                        open_par = None
            elif words:  # a line with no readable word is dropped, its start mark too
                if "<%>" in text or mark == "@" or last.get(code, (None,))[0] != page:
                    last[code] = (page, [])
                    pars.append((code, page, last[code][1]))
                last[code][1].extend(words)
    return pars


def latin(path, opts):
    words = []
    for seg in ET.parse(path).getroot().iter():
        if seg.tag.endswith("seg") and seg.get("type") == "verse":
            words.extend(re.findall(r"[^\W\d_]+", "".join(seg.itertext()).lower()))
    size, per_page = 40, int(opts["latin_page"])
    n = min(int(opts["latin_pars"]), len(words) // size)
    return [("latin", i // per_page, words[i * size:(i + 1) * size]) for i in range(n)]


def profile(words):
    n = len(words)
    return {w: c / n for w, c in Counter(words).items()}


def js(p, q):
    """Jensen-Shannon divergence in bits; only shared words move it away from 1."""
    if len(q) < len(p):
        p, q = q, p
    terms = [1.0]
    for w, a in p.items():
        b = q.get(w)
        if b is not None:
            terms.append(0.5 * a * math.log2(a / (a + b)))
            terms.append(0.5 * b * math.log2(b / (a + b)))
    return math.fsum(terms)


def chernoff_log10(vals, obs, k):
    """log10 bound on P(mean of k draws with replacement <= obs)."""
    def f(t):
        return math.log(math.fsum(math.exp(t * (obs - v)) for v in vals) / len(vals))
    lo, hi = 0.0, 200.0
    for _ in range(30):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if f(a) < f(b):
            hi = b
        else:
            lo = a
    return k * min(0.0, f((lo + hi) / 2)) / math.log(10)


def measure(name, pars, opts, bound):
    """pars: paragraphs of one text in order, short ones included."""
    kept = [(i, page, profile(w)) for i, (_, page, w) in enumerate(pars) if len(w) >= 20]
    pairs = [(a, b) for a, b in zip(kept, kept[1:])
             if a[1] == b[1] and (opts["pairs"] == "kept" or b[0] == a[0] + 1)]
    cons = [js(a[2], b[2]) for a, b in pairs]
    obs = math.fsum(cons) / len(cons)
    cross = [js(a[2], b[2]) for i, a in enumerate(kept) for b in kept[i + 1:] if a[1] != b[1]]
    exact = math.fsum(cross) / len(cross)
    out = {
        "paragraphs": len(kept), "pairs": len(cons), "js_consecutive": obs,
        "cross_pairs": len(cross), "exact_random_mean": exact,
        "exact_pair_sd": math.sqrt(math.fsum((v - exact) ** 2 for v in cross) / len(cross)),
        "draws": {},
    }
    for draws in (200, 50):
        rng = random.Random(f"t1385:{name}:{draws}")
        k = int(opts["per_draw"])
        means = [math.fsum(rng.choices(cross, k=k)) / k for _ in range(draws)]
        mean = math.fsum(means) / draws
        sd = math.sqrt(math.fsum((m - mean) ** 2 for m in means) / (draws - 1))
        hits = sum(m <= obs for m in means)
        out["draws"][str(draws)] = {
            "mean": mean, "sd": sd, "se": sd / math.sqrt(draws), "min": min(means),
            "hits": hits, "p": (hits + 1) / (draws + 1),
        }
    if bound:
        out["chernoff_log10"] = chernoff_log10(cross, obs, int(opts["per_draw"]))
    return out


def recount(dl, opts, bound=True):
    zl = os.path.join(dl, "ivtff", "ZL3b-n.txt")
    lat = os.path.join(dl, "bible", "Latin.xml")
    vpars = voynich(zl, opts)
    texts = {
        "A": [p for p in vpars if p[0] == "A"],
        "B": [p for p in vpars if p[0] == "B"],
        "Latin": latin(lat, opts),
    }
    sha = {os.path.basename(p): hashlib.sha256(open(p, "rb").read()).hexdigest()
           for p in (zl, lat)}
    return {"options": opts, "inputs": sha,
            "texts": {n: measure(n, p, opts, bound) for n, p in texts.items()}}


def main(argv):
    dl, out = argv[0], argv[1]
    opts = dict(OPTS)
    for i, a in enumerate(argv):
        if a == "--set":
            key, value = argv[i + 1].split("=", 1)
            if key not in opts:
                raise SystemExit(f"unknown option {key}")
            opts[key] = value
    low_priority()
    os.makedirs(out, exist_ok=True)
    res = recount(dl, opts)
    with open(os.path.join(out, "recount.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    for name, t in res["texts"].items():
        d = t["draws"]["200"]
        print(f"{name:6s} pars {t['paragraphs']} pairs {t['pairs']} cons {t['js_consecutive']:.5f} "
              f"rand {d['mean']:.5f} exact {t['exact_random_mean']:.5f} p {d['p']:.4f} "
              f"bound 1e{t.get('chernoff_log10', 0):.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])

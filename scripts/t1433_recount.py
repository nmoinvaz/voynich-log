"""Line-edge word forms in ZL3b, Currier A and B.

usage: t1433_recount.py IVTFF OUT.json
"""
import json
import re
import sys
from collections import Counter


def clean(body, braces):
    body = re.sub(r"<!.*?>", "", body)
    body = body.replace("<->", " ").replace("<~>", " ")
    body = re.sub(r"<.*?>", "", body)
    body = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", body)
    if braces == "drop":
        body = re.sub(r"\{[^}]*\}", "", body)
    else:
        body = body.replace("{", "").replace("}", "")
    body = re.sub(r"@\d+;", "?", body)
    return [w for w in re.split(r"[.,\s]+", body.lower().replace("'", "")) if w]


def lines(path, braces):
    lang = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            head = re.match(r"<(f[0-9a-zA-Z]+)>\s", raw)
            if head:
                m = re.search(r"\$L=([AB])", raw)
                lang = m.group(1) if m else None
                continue
            loc = re.match(r"<f[0-9a-zA-Z]+\.\d+,.(\w)\w*(?:;\w)?>\s+(.*)", raw)
            if loc and lang and loc.group(1) == "P":
                yield lang, clean(loc.group(2), braces)


def measure(rows):
    pools = {"initial": Counter(), "final": Counter(), "mid": Counter()}
    nlines = 0
    for words in rows:
        if len(words) < 2:
            continue
        nlines += 1
        for slot, group in (("initial", words[:1]), ("final", words[-1:]), ("mid", words[1:-1])):
            pools[slot].update(w for w in group if re.fullmatch("[a-z]+", w))
    mid = pools["mid"]
    nmid = sum(mid.values())
    out = {"lines": nlines, "mid_words": nmid}
    for edge in ("initial", "final"):
        pool = pools[edge]
        n = sum(pool.values())
        top = pool.most_common(20)
        rare = [w for w, c in top if mid[w] / nmid < 0.2 * c / n]
        out[edge] = {
            "words": n,
            "rare_count": len(rare),
            "rare": rare,
            "top": [[w, c, mid[w]] for w, c in top],
            "cut_count": top[-1][1],
            "tied_outside": sorted(w for w, c in pool.items() if c == top[-1][1] and w not in dict(top)),
        }
    return out


def main(path, dest):
    result = {}
    for braces in ("keep", "drop"):
        rows = list(lines(path, braces))
        result[braces] = {lang: measure(w for l, w in rows if l == lang) for lang in "AB"}
    with open(dest, "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])

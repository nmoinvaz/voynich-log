"""Line-edge word forms in ZL3b, Currier A and B.

usage: t1433_recount.py IVTFF OUT.json
"""
import json
import re
import sys
from collections import Counter


BLIND = {"braces": "keep", "unreadable": "hold", "minlen": 2, "drawing_gap": "both", "apostrophe": "strip",
         "capitals": "lower", "rosettes": "in"}
REVIEWED = {"braces": "drop", "unreadable": "remove", "minlen": 3, "drawing_gap": "arrow", "apostrophe": "bad",
            "capitals": "bad", "rosettes": "out"}


def clean(body, how):
    braces = how["braces"]
    body = re.sub(r"<!.*?>", "", body)
    body = body.replace("<->", " ")
    if how["drawing_gap"] == "both":
        body = body.replace("<~>", " ")
    body = re.sub(r"<.*?>", "", body)
    body = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", body)
    if braces == "drop":
        body = re.sub(r"\{[^}]*\}", "", body)
    else:
        body = body.replace("{", "").replace("}", "")
    body = re.sub(r"@\d+;", "?", body)
    if how["capitals"] == "lower":
        body = body.lower()
    if how["apostrophe"] == "strip":
        body = body.replace("'", "")
    words = [w for w in re.split(r"[.,\s]+", body) if w]
    if how["unreadable"] == "remove":
        words = [w for w in words if re.fullmatch("[a-z]+", w)]
    return words


def lines(path, how):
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
            if loc and lang and loc.group(1) == "P" and (how["rosettes"] == "in" or not raw.startswith("<fRos")):
                yield lang, clean(loc.group(2), how)


def measure(rows, minlen):
    pools = {"initial": Counter(), "final": Counter(), "mid": Counter()}
    nlines = 0
    for words in rows:
        if len(words) < minlen:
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
        def is_rare(w):
            return mid[w] / nmid < 0.2 * pool[w] / n

        rare = [w for w, c in top if is_rare(w)]
        cut = top[-1][1]
        above = sum(is_rare(w) for w, c in top if c > cut)
        tied = [is_rare(w) for w, c in pool.items() if c == cut]
        seats = sum(c == cut for _, c in top)
        out[edge] = {
            "words": n,
            "rare_count": len(rare),
            "rare": rare,
            "top": [[w, c, mid[w]] for w, c in top],
            "cut_count": cut,
            "tie_range": [above + max(0, seats - (len(tied) - sum(tied))), above + min(seats, sum(tied))],
            "tied_outside": sorted(w for w, c in pool.items() if c == top[-1][1] and w not in dict(top)),
        }
    return out


def run(path, how):
    rows = list(lines(path, how))
    return {lang: measure((w for l, w in rows if l == lang), how["minlen"]) for lang in "AB"}


def main(path, dest):
    result = {"blind_keep": run(path, BLIND), "blind_drop": run(path, dict(BLIND, braces="drop")),
              "reviewed_drop": run(path, REVIEWED),
              "reviewed_keep": run(path, dict(REVIEWED, braces="keep"))}
    for step, value in BLIND.items():
        if REVIEWED[step] != value:
            result["undo_" + step] = run(path, dict(REVIEWED, **{step: value}))
    with open(dest, "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])

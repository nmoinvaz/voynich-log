"""Independent count of the label closing share against matched running text under four comma joins.
Usage: t1506_recount.py DL OUT.json"""
import json
import random
import re
import statistics
import sys

CLOSERS = set("ynrlmsg")
JOINS = {"original": "", "text": "PRC", "labels": "L", "full": "PRCL"}
FILES = {"ZL": "ivtff/ZL3b-n.txt", "GC": "ivtff_eva/GC-eva.txt"}


def load(path):
    pages, loci = {}, []
    for line in open(path, encoding="utf-8"):
        head = re.match(r"<(f\w+)>\s*(<!.*>)?", line)
        if head:
            pages[head[1]] = dict(re.findall(r"\$(\w)=(\w)", head[2] or ""))
            continue
        locus = re.match(r"<(f\w+)\.\w+,[@+=*&~/!](\w)\w?>\s+(.*)", line.rstrip("\n"))
        if locus:
            loci.append(locus.groups())
    return pages, loci


def join(text):
    """Return the text without commas outside <...>, and how many were removed."""
    parts = re.split(r"(<[^>]*>)", text)
    removed = sum(p.count(",") for p in parts[::2])
    parts[::2] = [p.replace(",", "") for p in parts[::2]]
    return "".join(parts), removed


def words(text, keep_braces):
    text = re.sub(r"<![^>]*>|<%>|<\$>", "", text)
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}]", "", text) if keep_braces else re.sub(r"\{[^}]*\}", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]{2,}", w)]


def count(pages, loci, kinds, keep_braces):
    labels, text, cuts = [], [], 0
    for page, kind, body in loci:
        if kind not in "LPRC":
            continue
        if kind in kinds:
            body, removed = join(body)
            cuts += removed
        for w in words(body, keep_braces):
            (labels if kind == "L" else text).append((page, w))
    by_type, by_lang = {}, {}
    for page, w in text:
        by_type.setdefault(pages[page].get("I"), []).append(w)
        by_lang.setdefault(pages[page].get("L"), []).append(w)
    everything = [w for _, w in text]
    pools = []
    for page, _ in labels:
        pool = by_type.get(pages[page].get("I"), [])
        if len(pool) < 300:
            pool = by_lang.get(pages[page].get("L")) or everything
        pools.append([w[-1] in CLOSERS for w in pool])
    rng = random.Random(409)
    draws = sorted(sum(rng.choice(p) for p in pools) / len(pools) for _ in range(2000))
    closed = sum(w[-1] in CLOSERS for _, w in labels)
    text_closed = sum(w[-1] in CLOSERS for w in everything)
    share, lo, hi = closed / len(labels), draws[10], draws[1989]
    return {"cuts": cuts, "labels": len(labels), "closed": closed, "share": share,
            "text_words": len(everything), "text_closed": text_closed, "nonclosing": len(everything) - text_closed,
            "matched": statistics.fmean(draws), "sigma": statistics.stdev(draws), "lo": lo, "hi": hi,
            "call": "replicates" if lo <= share <= hi else "contradicts",
            "answer": "less" if share < lo else "more" if share > hi else "as text"}


def main(dl, out):
    res = {}
    for reading, name in FILES.items():
        pages, loci = load(f"{dl}/{name}")
        for loader, keep in (("logged", False), ("committed", True)):
            for join_name, kinds in JOINS.items():
                res[f"{reading} {join_name} {loader}"] = count(pages, loci, kinds, keep)
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    for k, v in res.items():
        print(f"{k:26} cuts {v['cuts']:5} labels {v['labels']:5} {v['closed']:4} {v['share']:.3f} text {v['text_words']} {v['text_closed']} "
              f"non {v['nonclosing']} matched {v['matched']:.3f} {v['lo']:.3f}-{v['hi']:.3f} {v['call']}")


if __name__ == "__main__":
    main(*sys.argv[1:])

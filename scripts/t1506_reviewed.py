"""The same count under the conventions of the reviewed code, with T409's report rebuilt line by line.
Usage: t1506_reviewed.py DL OUT.json"""
import collections
import json
import random
import re
import statistics
import sys

from t1506_recount import FILES, JOINS, join

LOCUS = re.compile(r"<(f\w+?)\.(\d+),[@+=*&~]?([A-Z])\w*>\s*(.*)")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CLOSE = set("ynrlmsg")


def load(path):
    pages, loci = {}, []
    for raw in open(path, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if head:
            pages[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
        locus = LOCUS.match(raw)
        if locus:
            loci.append((locus[1], locus[3], locus[4]))
    return pages, loci


def words(loci, kinds, keep_braces):
    out, cuts = [], 0
    for page, kind, body in loci:
        if kind in kinds:
            body, removed = join(body)
            cuts += removed
        body = re.sub(r"<!.*?>", "", body)
        body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body).replace("<->", ".")
        body = re.sub(r"[{}]", "", body) if keep_braces else re.sub(r"\{[^}]*\}", "", body)
        body = re.sub(r"<[^>]*>", "", body)
        for w in re.split(r"[.,]", body):
            if re.fullmatch(r"[a-z]+", w):
                g = tuple(GLYPH.findall(w))
                if len(g) >= 2:
                    out.append((page, kind, g))
    return out, cuts


def report(pages, readings):
    """Count both slots of the report from one seeded stream; readings holds (name, words)."""
    rng = random.Random(409)
    rows, desc, stats, answers = [], [], {}, {}
    for name, found in readings:
        labels = [(p, g) for p, t, g in found if t == "L"]
        text = [(p, g) for p, t, g in found if t in "PRC"]
        by_type, by_lang = collections.defaultdict(list), collections.defaultdict(list)
        for page, g in text:
            by_type[pages.get(page, {}).get("I")].append(g)
            by_lang[pages.get(page, {}).get("L")].append(g)
        pools = []
        for page, _ in labels:
            head = pages.get(page, {})
            pool = by_type.get(head.get("I"), [])
            pools.append(pool if len(pool) >= 300 else by_lang.get(head.get("L")) or [g for _, g in text])
        n = len(labels)
        closed = sum(g[-1] in CLOSE for _, g in labels)
        share = closed / n
        draws = sorted(sum(rng.choice(p)[-1] in CLOSE for p in pools) / n for _ in range(2000))
        lo, hi, mean = draws[10], draws[1989], sum(draws) / 2000
        answer = "as text" if lo <= share <= hi else "less" if share < lo else "more"
        answers[name] = answer
        text_closed = sum(g[-1] in CLOSE for _, g in text)
        stats[name] = {"labels": n, "closed": closed, "share": share, "text_words": len(text), "text_closed": text_closed,
                       "nonclosing": len(text) - text_closed, "matched": mean, "sigma": statistics.stdev(draws),
                       "lo": lo, "hi": hi, "answer": answer, "call": "replicates" if answer == "as text" else "contradicts"}
        rows.append(f"| {name} | {n} | {share:.3f} | {mean:.3f} | {lo:.3f}-{hi:.3f} | {answer} |")
        own = collections.Counter(g[-1] if g[-1] in CLOSE else "other" for _, g in labels)
        drawn = collections.Counter(rng.choice(p)[-1] for p in pools for _ in range(20))
        drawn = collections.Counter(x if x in CLOSE else "other" for x in drawn.elements())
        total = sum(drawn.values())
        desc.append(f"| {name} | " + " | ".join(f"{own[c] / n:.2f} / {drawn[c] / total:.2f}"
                                                for c in ("y", "n", "l", "r", "m", "s", "g", "other")) + " |")
        first = collections.Counter(g[0] for _, g in labels)
        first_drawn = collections.Counter(rng.choice(p)[0] for p in pools for _ in range(20))
        desc.append(f"| {name} first glyph | "
                    + ", ".join(f"{x} {c / n:.2f} ({first_drawn[x] / total:.2f})" for x, c in first.most_common(6))
                    + " | | | | | | | |")
    verdict = answers["ZL"] if answers["ZL"] == answers["IT"] else "undecided"
    return stats, rows + desc + [f"Verdict: labels close {verdict}." if verdict != "undecided" else "Verdict: undecided."]


def main(dl, out):
    res = {}
    other = load(f"{dl}/ivtff/IT2a-n.txt")[1]
    for reading, name in FILES.items():
        pages, loci = load(f"{dl}/{name}")
        for loader, keep in (("braces_kept", True), ("braces_deleted", False)):
            for join_name, kinds in JOINS.items():
                found, cuts = words(loci, kinds, keep)
                stats, lines = report(pages, (("ZL", found), ("IT", words(other, "", keep)[0])))
                res[f"{reading} {join_name} {loader}"] = dict(stats["ZL"], cuts=cuts, lines=lines)
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    for k, v in res.items():
        print(f"{k:30} cuts {v['cuts']:5} labels {v['labels']:5} {v['closed']:4} {v['share']:.3f} text {v['text_words']} {v['text_closed']} "
              f"non {v['nonclosing']} matched {v['matched']:.3f} {v['lo']:.3f}-{v['hi']:.3f} {v['call']}")


if __name__ == "__main__":
    main(*sys.argv[1:])

#!/usr/bin/env python3
"""T1360 blind recount of T167, following results/t1360/plan.md.

usage: t1360_recount.py ZL3b-n.txt OUT.json [BIG_DRAWS]
"""
import collections
import hashlib
import json
import random
import re
import sys

HANDS = ["1", "2", "3", "4", "5", "?"]
SECTIONS = ["B", "C", "H", "P", "S", "T"]
POSITIONS = ["first", "last", "mid"]
DRAWS = 500

PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(?:<!(.*)>)?\s*$")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[0-9]+,[^A-Za-z]([A-Za-z])[0-9A-Za-z]?[^>]*>\s*(.*)$")


def words_of(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)*\]", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def read(path):
    """Return {page: {"hand", "section", "lines": [[ligature flag, ...], ...]}}."""
    pages = {}
    loci = collections.Counter()
    with open(path, encoding="utf-8") as f:
        for raw in f:
            raw = raw.rstrip("\n")
            if raw.startswith("#"):
                continue
            m = PAGE.match(raw)
            if m:
                head = dict(re.findall(r"\$([A-Z])=(\S)", m.group(2) or ""))
                hand = head.get("H", "?")
                pages[m.group(1)] = {"hand": "?" if hand == "@" else hand,
                                     "section": head.get("I", "?"), "lines": []}
                continue
            m = LOCUS.match(raw)
            if not m:
                assert not raw.startswith("<"), raw
                continue
            loci[m.group(2)] += 1
            if m.group(2) != "P":
                continue
            words = words_of(m.group(3))
            if words:
                pages[m.group(1)]["lines"].append(["{" in w for w in words])
    return pages, loci


def position(i, n):
    if i == 0:
        return "first"
    return "last" if i == n - 1 else "mid"


def chi_square(hits, totals):
    n = sum(totals)
    share = sum(hits) / n
    chi = 0.0
    for h, t in zip(hits, totals):
        for obs, p in ((h, share), (t - h, 1 - share)):
            chi += (obs - t * p) ** 2 / (t * p)
    return chi


def seeded(*parts):
    return random.Random("-".join(("T1360",) + parts))


def page_test(pages, key, groups, draws, rng):
    units = [(p[key], sum(map(len, p["lines"])), sum(map(sum, p["lines"])))
             for p in pages.values() if p["lines"] and p[key] in groups]
    labels = [u[0] for u in units]
    index = {g: i for i, g in enumerate(groups)}

    def stat(labels):
        hits = [0] * len(groups)
        totals = [0] * len(groups)
        for label, (_, n, k) in zip(labels, units):
            i = index[label]
            hits[i] += k
            totals[i] += n
        return chi_square(hits, totals), hits, totals

    observed, hits, totals = stat(labels)
    ge = 0
    for _ in range(draws):
        rng.shuffle(labels)
        ge += stat(labels)[0] >= observed - 1e-9
    return {"groups": {g: {"words": t, "ligature": h} for g, h, t in zip(groups, hits, totals)},
            "chi_square": observed, "draws": draws, "hits": ge, "p": (ge + 1) / (draws + 1),
            "pages": len(units),
            "left_out_words": sum(sum(map(len, p["lines"])) for p in pages.values()
                                  if p[key] not in groups)}


def position_test(pages, draws, rng):
    index = {g: i for i, g in enumerate(POSITIONS)}
    totals = [0, 0, 0]
    slots = []
    for page in pages.values():
        flags = [f for line in page["lines"] for f in line]
        where = [index[position(i, len(line))] for line in page["lines"] for i in range(len(line))]
        for w in where:
            totals[w] += 1
        if flags:
            slots.append((flags, where))

    def hits_of():
        hits = [0, 0, 0]
        for flags, where in slots:
            for f, w in zip(flags, where):
                if f:
                    hits[w] += 1
        return hits

    hits = hits_of()
    observed = chi_square(hits, totals)
    ge = 0
    for _ in range(draws):
        for flags, _where in slots:
            rng.shuffle(flags)
        ge += chi_square(hits_of(), totals) >= observed - 1e-9
    return {"groups": {g: {"words": t, "ligature": h} for g, h, t in zip(POSITIONS, hits, totals)},
            "chi_square": observed, "draws": draws, "hits": ge, "p": (ge + 1) / (draws + 1),
            "pages": len(slots), "left_out_words": 0}


def position_big(pages, draws, rng):
    """Same null as position_test, drawing only the slots the ligature words land in."""
    index = {g: i for i, g in enumerate(POSITIONS)}
    totals = [0, 0, 0]
    observed_hits = [0, 0, 0]
    slots = []
    for page in pages.values():
        flags = [f for line in page["lines"] for f in line]
        where = [index[position(i, len(line))] for line in page["lines"] for i in range(len(line))]
        for f, w in zip(flags, where):
            totals[w] += 1
            observed_hits[w] += f
        if any(flags):
            slots.append((where, sum(flags)))
    observed = chi_square(observed_hits, totals)
    ge = 0
    for _ in range(draws):
        hits = [0, 0, 0]
        for where, k in slots:
            for w in rng.sample(where, k):
                hits[w] += 1
        ge += chi_square(hits, totals) >= observed - 1e-9
    return {"draws": draws, "hits": ge, "p": (ge + 1) / (draws + 1)}


def main():
    path, out = sys.argv[1], sys.argv[2]
    big = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    pages, loci = read(path)
    result = {
        "sha256": digest,
        "pages": len(pages),
        "loci_by_type": dict(sorted(loci.items())),
        "paragraph_words": sum(len(l) for p in pages.values() for l in p["lines"]),
        "paragraph_lines": sum(len(p["lines"]) for p in pages.values()),
        "hand": page_test(pages, "hand", HANDS, DRAWS, seeded("hand")),
        "section": page_test(pages, "section", SECTIONS, DRAWS, seeded("section")),
        "position": position_test(pages, DRAWS, seeded("position")),
    }
    if big:
        result["big"] = {
            "hand": page_test(pages, "hand", HANDS, big, seeded("hand", "big")),
            "section": page_test(pages, "section", SECTIONS, big, seeded("section", "big")),
            "position": position_big(pages, big, seeded("position", "big")),
        }
        result["big"] = {k: {f: v[f] for f in ("draws", "hits", "p")}
                         for k, v in result["big"].items()}
    for test in ("hand", "section", "position"):
        r = result[test]
        print(f"{test}: chi-square {r['chi_square']:.6f} p {r['p']:.6f} "
              f"left out {r['left_out_words']}")
        for g, c in r["groups"].items():
            print(f"  {g}: {c['words']} words, {c['ligature']} ligature, "
                  f"{100 * c['ligature'] / c['words']:.2f}%")
        if big:
            print(f"  {big} draws: p {result['big'][test]['p']:.6f}")
    with open(out, "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()

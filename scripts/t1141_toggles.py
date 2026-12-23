#!/usr/bin/env python3
"""T1141: measure each unstated convention (blind choice vs the one T406's code takes) on the pair and joined counts.

usage: t1141_toggles.py DL OUT_CSV     (draws 0, no exact null; ~3 min)
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1141_recount as rc  # noqa: E402

REVIEWED = dict(unread="skip", apos="skip", trail="skip", pages="rv", locre="strict", alt="any", nsym_den="occ", nsd="pop", join="glyphs")
DESC = {
    "pages": "page set (all headers with $L=A/B, fRos included | f<digits>[rv]<digit>? only)",
    "locre": "P locus pattern (any flag and suffix | flag [@+*=~&]? and P\w? only)",
    "unread": "word with ? or a non-letter: breaks adjacency | dropped, neighbours stay adjacent",
    "apos": "apostrophe: removed from the word | word holding it is dropped",
    "trail": "trailing - or =: stripped | word is dropped",
    "alt": "[a] without colon: left as is | read as a",
    "brace": "{x}: letters kept | whole group unreadable",
    "gap": "<-> between words: ends adjacency | ignored",
    "nonletter": "@NNN; word: dropped | one symbol",
    "nsym_den": "20% rule denominator: words holding the symbol | occurrences of the symbol",
    "join": "joined test: string concatenation | glyph-tuple concatenation (c+h, s+h do not merge)",
    "nsd": "sd of the null draws: n-1 | n",
}


def run(conv):
    res = rc.run(DL, None, conv, draws=0, quiet=True)
    return {(r["text"], r["lang"], r["cls"]): (r["pairs"], r["k"], r["nsyms"]) for r in res}


def diff(a, b):
    rows = []
    for key in a:
        if a[key] != b[key]:
            rows.append((key, a[key], b[key]))
    return rows


def fmt(d):
    if not d:
        return "no change"
    parts = []
    for (t, l, c), x, y in d:
        what = []
        if x[0] != y[0]:
            what.append(f"pairs {x[0]}->{y[0]}")
        if x[1] != y[1]:
            what.append(f"joined {x[1]}->{y[1]}")
        if x[2] != y[2]:
            what.append(f"N symbols {x[2]}->{y[2]}")
        parts.append(f"{t} {l} {c}: " + ", ".join(what))
    return "; ".join(parts)


if __name__ == "__main__":
    rc.set_priority()
    DL, OUT = sys.argv[1], sys.argv[2]
    blind = dict(rc.CONV)
    blind["exact"] = "no"
    rev = dict(blind)
    rev.update(REVIEWED)
    base_b, base_r = run(blind), run(rev)
    rows = [["convention", "description", "blind", "T406 code", "rows changed, blind + T406 value alone", "rows changed, T406 set with blind value"]]
    for k in ["pages", "locre", "unread", "apos", "trail", "alt", "brace", "gap", "nonletter", "nsym_den", "join", "nsd"]:
        bv = blind[k]
        rv = rev[k]
        alone = diff(base_b, run(dict(blind, **{k: rv}))) if rv != bv else []
        loo = diff(base_r, run(dict(rev, **{k: bv}))) if rv != bv else []
        if k == "brace":
            tv = "keep"
            alone = diff(base_b, run(dict(blind, brace="drop")))
            loo = diff(base_r, run(dict(rev, brace="drop")))
            rows.append([k, DESC[k], "keep", "keep", "n/a (sensitivity: drop) " + fmt(alone), "n/a (sensitivity: drop) " + fmt(loo)])
            continue
        if k in ("gap", "nonletter"):
            alt = {"gap": "keep", "nonletter": "unit"}[k]
            alone = diff(base_b, run(dict(blind, **{k: alt})))
            loo = diff(base_r, run(dict(rev, **{k: alt})))
            rows.append([k, DESC[k], bv, rv, f"sensitivity ({alt}): " + fmt(alone), f"sensitivity ({alt}): " + fmt(loo)])
            continue
        rows.append([k, DESC[k], bv, rv, fmt(alone) if rv != bv else "same", fmt(loo) if rv != bv else "same"])
    with open(OUT, "w", newline="\n", encoding="utf-8") as fh:
        csv.writer(fh).writerows(rows)
    print(OUT)

"""Recount T685: later-line opening shares of y, t and ch per hand (T1514)."""
import json
import random
import re
import sys
from math import floor, sqrt
from pathlib import Path

READINGS = ("ZL3b", "IT2a")
HANDS = ("1", "2", "3", "4", "5")
GLYPHS = ("y", "t", "ch")
LOWER = {"ch"}
ALPHA = 0.01
HEADER = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[0-9a-zA-Z]+,(.)(.)[^>]*>\s*(.*)$")

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
# Choices T685's reports leave open. BASE is the blind one, CODE the one T685's code takes.
BASE = {"tilde": "split", "arrow": "split", "nonalpha": "drop", "pages": "all", "lang": "AB",
        "wordless": "break", "inventory": "words"}
CODE = dict(BASE, tilde="join", pages="numbered", wordless="ignore", inventory="initials")


def words(text, opt):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", "." if opt["arrow"] == "split" else "")
    text = text.replace("<~>", "." if opt["tilde"] == "split" else "")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    out = [w for w in re.split(r"[.,\s]+", text) if w]
    if opt["nonalpha"] == "drop":
        out = [w for w in out if re.fullmatch("[a-z]+", w)]
    return out


def read(path, opt):
    """Page variables and paragraphs of (page, words per line), in file order."""
    pages, paragraphs, current, last = {}, [], None, None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = HEADER.match(raw)
        if m:
            pages[m[1]] = dict(re.findall(r"\$(\w)=(\S)", m[2] or ""))
            continue
        m = LOCUS.match(raw)
        if not m or m[3] != "P":
            continue
        if opt["pages"] == "numbered" and not re.fullmatch(r"f\d+[rv]\d?", m[1]):
            continue
        page, mark, text = m[1], m[2], m[4]
        line = words(text, opt)
        if not line and opt["wordless"] == "ignore":
            continue
        if page != last or mark == "@" or "<%>" in text:
            current = None
        last = page
        if not line:
            continue
        if current is None:
            current = (page, [])
            paragraphs.append(current)
        current[1].append(line)
    return pages, paragraphs


def distribution(cells):
    """Integer weights of the number of glyph openings over (k, n) lines."""
    dist, total = [1], 1
    for k, n in cells:
        total *= n
        if k == 0:
            dist = [n * v for v in dist] + [0]
        elif k == n:
            dist = [0] + [n * v for v in dist]
        else:
            new = [(n - k) * v for v in dist] + [0]
            for i, v in enumerate(dist):
                new[i + 1] += k * v
            dist = new
    return dist, total


def tails(dist, total, lower):
    out, run = [0.0] * len(dist), 0
    order = range(len(dist)) if lower else range(len(dist) - 1, -1, -1)
    for i in order:
        run += dist[i]
        out[i] = run / total
    return out


def cell(lines, glyph, dist_total=None):
    ks = [(sum(w.startswith(glyph) for w in ln), len(ln)) for ln in lines]
    opens = sum(ln[0].startswith(glyph) for ln in lines)
    tokens = sum(k for k, _ in ks)
    mean = sum(k / n for k, n in ks)
    var = sum(k * (n - k) / (n * n) for k, n in ks)
    return ks, opens, tokens, mean, var


def gate(lines, glyph, delta, tokens, tail, dist, total, opt):
    size = floor(abs(delta) * tokens + 0.5)
    shift = size if delta > 0 else -size
    rng = random.Random(685)
    if opt["inventory"] == "initials":
        lines = [[GLYPH.match(w)[0] for w in ln] for ln in lines]
    inventories = [sorted(ln) for ln in lines]
    detected = false = completed = 0
    trials = []
    for _ in range(20):
        drawn = []
        for inv in inventories:
            ln = list(inv)
            j = rng.randrange(len(ln))
            ln[0], ln[j] = ln[j], ln[0]
            drawn.append(ln)
        base = sum(ln[0].startswith(glyph) for ln in drawn)
        false += tail[base] < ALPHA
        want = shift > 0
        eligible = [ln for ln in drawn
                    if ln[0].startswith(glyph) != want
                    and any(w.startswith(glyph) == want for w in ln)]
        planted = None
        if len(eligible) >= size:
            completed += 1
            for ln in rng.sample(eligible, size):
                j = rng.choice([i for i, w in enumerate(ln) if w.startswith(glyph) == want])
                ln[0], ln[j] = ln[j], ln[0]
            planted = sum(ln[0].startswith(glyph) for ln in drawn)
            assert planted == base + shift
            assert all(sorted(a) == b for a, b in zip(drawn, inventories))
            detected += tail[planted] < ALPHA
        trials.append([base, tail[base], planted, None if planted is None else tail[planted]])
    ks = [(sum(w.startswith(glyph) for w in ln), len(ln)) for ln in lines]
    low = sum(k == n for k, n in ks)
    high = sum(k > 0 for k, _ in ks)

    def exact(move):
        hit = sum(v for b, v in enumerate(dist)
                  if low <= b + move <= high and tail[b + move] < ALPHA)
        return hit / total

    return {"shift": shift, "completed": completed, "detected": detected, "false": false,
            "exact_false": exact(0), "exact_detection": exact(shift),
            "testable": detected >= 16, "trials": trials}


def verdict(cells):
    testable = [c for c in cells if c["testable"]]
    if len(testable) < 2:
        return "untestable"
    hits = [c for c in testable if c["p"] < ALPHA]
    if len(hits) == len(testable):
        return "shared"
    if len(hits) == 1 and all(c["p"] > 0.05 for c in testable if c is not hits[0]):
        return "one hand's"
    return "mixed"


def run(data, opt, with_gate=True):
    loaded = {r: read(data / f"{r}-n.txt", opt) for r in READINGS}
    hand_of = {p: v.get("H") for p, v in loaded["ZL3b"][0].items()}
    result = {"pooled": {}, "readings": {}}
    later = {}
    for reading, (pages, paragraphs) in loaded.items():
        rows = [(p, pages[p].get("L"), lines) for p, lines in paragraphs
                if opt["lang"] == "any" or pages[p].get("L") in ("A", "B")]
        later[reading] = rows
    pooled_lines = [ln for _, _, lines in later["ZL3b"] for ln in lines[1:]]
    delta = {}
    for g in GLYPHS:
        _, opens, tokens, mean, _ = cell(pooled_lines, g)
        delta[g] = (opens - mean) / (2 * tokens)
        result["pooled"][g] = {"tokens": tokens, "opens": opens, "mean": mean, "delta": delta[g]}
    for reading, rows in later.items():
        out = {"hands": {}, "cells": [], "sections": {}}
        lost = 0
        for page, _, lines in rows:
            if hand_of.get(page) not in HANDS:
                lost += len(lines) - 1
        out["excluded_later_lines"] = lost
        for lang in ("A", "B"):
            sec = [ln for _, l, lines in rows if l == lang for ln in lines[1:]]
            for g in GLYPHS:
                _, opens, tokens, mean, _ = cell(sec, g)
                out["sections"][f"{lang} {g}"] = [opens, tokens, mean]
        for hand in HANDS:
            paras = [lines for p, _, lines in rows if hand_of.get(p) == hand]
            lines = [ln for para in paras for ln in para[1:]]
            out["hands"][hand] = {
                "paragraphs": len(paras), "lines": sum(map(len, paras)), "later": len(lines),
                "languages": {l: sum(len(x) - 1 for p, L, x in rows
                                     if hand_of.get(p) == hand and L == l) for l in "AB"}}
            for g in GLYPHS:
                c = {"hand": hand, "glyph": g, "later": len(lines), "testable": False}
                ks, opens, tokens, mean, var = cell(lines, g)
                c["tokens"] = tokens
                if tokens:
                    dist, total = distribution(ks)
                    tail = tails(dist, total, g in LOWER)
                    c.update(opens=opens, share=opens / tokens, mean=mean,
                             expected_share=mean / tokens, sd=sqrt(var),
                             z=(opens - mean) / sqrt(var), p=tail[opens])
                    if with_gate:
                        c.update(gate(lines, g, delta[g], tokens, tail, dist, total, opt))
                out["cells"].append(c)
        if with_gate:
            out["verdicts"] = {g: verdict([c for c in out["cells"] if c["glyph"] == g])
                               for g in GLYPHS}
        result["readings"][reading] = out
    return result


if __name__ == "__main__":
    data = Path(sys.argv[1]).expanduser()
    args = sys.argv[2:]
    start = CODE if "code" in args else BASE
    opt = dict(start, **dict(a.split("=") for a in args if "=" in a))
    json.dump({"options": opt, **run(data, opt)}, sys.stdout, indent=1)
    print()

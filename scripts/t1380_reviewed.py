"""Recount under the conventions read in the reviewed code, written after the blind pass.
Usage: t1380_reviewed.py OUT"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1380_recount import CELLS, DATA, GLYPH, INLINE, far, mi, sd, mean, words_of, zscore  # noqa: E402

BASE = {"delete": False, "drop_word": True, "at_start": True, "page_break": True,
        "glyph_edit": True, "min_two": True, "seed": True, "sample_sd": True}


def rows(c):
    lang, out = {}, []
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = m[3]
        start, end = "<%>" in t or (c["at_start"] and m[2] == "@"), "<$>" in t
        if c["drop_word"]:
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
            t = re.sub(r"<[^>]*>", "", t)
            t = re.sub(r"\{([^}]*)\}", "" if c["delete"] else r"\1", t).replace(",", ".")
            words = [w for w in t.split(".") if re.fullmatch("[a-z]+", w)]
        else:
            words = words_of(t, c["delete"])
        if words:
            out.append((lang.get(m[1]), m[1], [tuple(GLYPH.findall(w)) for w in words], start, end))
    return out


def paragraphs(all_rows, language, c):
    out, cur, page_now, open_ = [], None, None, False
    for lg, page, words, start, end in all_rows:
        if lg != language:
            continue
        new = start or cur is None or (page_now != page if c["page_break"] else not open_)
        page_now, open_ = page, not end
        if new:
            if cur is not None:
                out.append(cur)
            cur = (page, [])
            if start:
                continue
        cur[1].append(words)
    out.append(cur)
    return [(page, p) for page, p in out if len(p) >= (2 if c["min_two"] else 1)]


def sections():
    out = {}
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("I")
    return out


class Text:
    def __init__(self, paras, c):
        section, strata = sections(), defaultdict(list)
        self.c, self.words, self.lines = c, [], []
        self.lag = {1: [], 2: []}
        for page, p in paras:
            base = len(self.words)
            for i, line in enumerate(p):
                strata[section.get(page), min(i, 4), i == len(p) - 1].append(base + i)
                self.words.append(line[0])
                self.lines.append(line)
            for k in (1, 2):
                self.lag[k] += [(base + i, base + i + k) for i in range(len(p) - k)]
        self.strata = list(strata.values())

    def permuted(self, words, rng, redraw=False):
        out = words[:]
        for ids in self.strata:
            values = [words[i] for i in ids]
            new = [rng.choice(values) for _ in ids] if redraw else rng.sample(values, len(values))
            for i, v in zip(ids, new):
                out[i] = v
        return out

    def differs(self, a, b):
        if a[0] == b[0]:
            return False
        return far(a, b) if self.c["glyph_edit"] else far("".join(a), "".join(b))

    def pairs(self, words, k):
        return [(words[i][0], words[j][0]) for i, j in self.lag[k] if self.differs(words[i], words[j])]

    def score(self, words, seed):
        rng = random.Random(seed)
        p1, p2 = self.pairs(words, 1), self.pairs(words, 2)
        m1, m2 = mi(p1), mi(p2)
        null1, diff = [], []
        for _ in range(500):
            s = self.permuted(words, rng)
            a, b = mi(self.pairs(s, 1)), mi(self.pairs(s, 2))
            null1.append(a)
            diff.append(a - b)
        z = zscore
        if self.c["sample_sd"]:
            z = lambda o, v: zscore(o, v) * ((len(v) - 1) / len(v)) ** 0.5
        return {"pairs": len(p1), "mi": m1, "z1": z(m1, null1), "zd": z(m1 - m2, diff)}


def voynich(c, language, other_seed=False):
    text = Text(paragraphs(rows(c), language, c), c)
    return text, text.score(text.words, 0 if other_seed or not c["seed"] else 9)


def controls(text, c, other_seed=False):
    out = {}
    for g in range(1, 6):
        words = text.permuted(text.words, random.Random(g), redraw=True)
        out[str(g)] = text.score(words, 0 if other_seed else g)
    return out


def exploratory(text, language, mode):
    w, lines = text.words, text.lines
    last = lambda i, s: lines[i][-1][-1] if len(lines[i]) > 1 else s[i][-1]
    sources = {
        "first_to_first": lambda s, i: s[i][0],
        "last_of_line": lambda s, i: last(i, s),
        "last_of_first_word": lambda s, i: s[i][-1],
        "second_word": lambda s, i: lines[i][1][0] if len(lines[i]) > 1 else None,
    }
    keep = {"all": lambda a, b: True, "differ": lambda a, b: a[0] != b[0], "t317": text.differs}[mode]

    def stats(s):
        pairs = [(i, j) for i, j in text.lag[1] if keep(s[i], s[j])]
        out = {name: mi([(a, s[j][0]) for i, j in pairs if (a := f(s, i)) is not None])
               for name, f in sources.items()}
        out["to_second_word"] = mi([(s[i][0], lines[j][1][0]) for i, j in pairs if len(lines[j]) > 1])
        cells = Counter((s[i][0], s[j][0]) for i, j in pairs)
        return out, [cells[x] for x in CELLS[language]]

    obs, counts = stats(w)
    rng = random.Random(9)
    null = [stats(text.permuted(w, rng)) for _ in range(500)]
    return {
        "z": {k: zscore(v, [n[0][k] for n in null]) for k, v in obs.items()},
        "cells": {a + "->" + b: {"count": counts[n], "expected": mean([x[1][n] for x in null]),
                                 "sd": sd([x[1][n] for x in null])}
                  for n, (a, b) in enumerate(CELLS[language])},
    }


def inline(c, language):
    found = {}
    for name, paras in (("paragraph_lines", [l for _, p in paragraphs(rows(c), language, c) for l in p]),
                        ("all_lines", [r[2] for r in rows(c) if r[0] == language])):
        pairs = [(a[0], b[0]) for line in paras for a, b in zip(line, line[1:])]
        left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
        joint = Counter(pairs)
        found[name] = {a + "->" + b: joint[a, b] * len(pairs) / (left[a] * right[b]) for a, b in INLINE}
    return found


def odd_starts(c):
    all_rows, out = rows(c), Counter()
    at_only = [r for r in rows(dict(c, at_start=False)) if not r[3]]
    plain = {(r[1], str(r[2])) for r in at_only}
    out["at_locus_without_paragraph_mark"] = sum(r[3] and (r[1], str(r[2])) in plain for r in all_rows)
    previous = {}
    for lg, page, _, start, end in all_rows:
        if lg in previous and previous[lg][0] != page and not start:
            out["page_change_without_start"] += 1
        previous[lg] = (page, end)
    return dict(out)


def main():
    result = {}
    for name, delete in (("kept", False), ("deleted", True)):
        c = dict(BASE, delete=delete)
        res = result[name] = {}
        for language in "AB":
            text, score = voynich(c, language)
            out = res[language] = {"voynich": score, "control": controls(text, c)}
            out["voynich_other_seed"] = voynich(c, language, True)[1]
            out["control_other_seed"] = controls(text, c, True)
            out["inline"] = inline(c, language)
            out["exploratory"] = {m: exploratory(text, language, m) for m in ("all", "differ", "t317")}
            if not delete:
                spread = [text.score(text.permuted(text.words, random.Random(g), True), g)
                          for g in range(1000, 1100)]
                out["control_sd"] = {k: sd([r[k] for r in spread]) for k in ("pairs", "mi", "z1", "zd")}
                print(language, "spread done", flush=True)
            print(name, language, score, flush=True)
    result["one_step_back"] = {
        step: {L: voynich(dict(BASE, **{step: False}), L)[1] for L in "AB"}
        for step in ("drop_word", "at_start", "page_break", "glyph_edit", "min_two", "seed", "sample_sd")}
    result["odd_starts"] = odd_starts(BASE)
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

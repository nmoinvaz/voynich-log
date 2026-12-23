#!/usr/bin/env python3
"""Recount under the reviewed scripts' conventions: t1292_reviewed.py OUTDIR [t653 t661 t679 t765]."""
import json
import re
import sys
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1292_recount as R
from t1292_lib import DATA, FILES, PAIRS, binom_draw, cls, glyphs, readable

HEAD = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
UNIT = re.compile(r"@\d{3};|.")
TABLE = HERE.parent / "results/t442/t442b_tables.json"


def raw_lines(name):
    text = (DATA / FILES[name]).read_text(encoding="utf-8").split("\n")
    if name != "GC":
        return text
    table = json.loads(TABLE.read_text())["GC"]
    out = []
    for raw in text:
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)", raw)
        if not m:
            out.append(raw)
            continue
        new = []
        for p in re.split(r"(<[^>]*>|[.,])", m[5]):
            if p and not p.startswith("<") and p not in ".,":
                p = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", p)
                p = re.sub(r"\{([^}]*)\}", r"\1", p)
                p = "".join(table.get(u, "?") for u in UNIT.findall(p) if not u.isspace())
            new.append(p)
        out.append(raw[:m.start(5)] + "".join(new))
    return out


def clean(text):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    return re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))


def load(name):
    """Lines holding a readable word; <~> is deleted, <-> splits."""
    lang, out = {}, []
    for raw in raw_lines(name):
        head = HEAD.match(raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = LOCUS.match(raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        words = [w for w in clean(t).replace(",", ".").split(".") if readable(w)]
        if words:
            out.append({"page": m[1], "sec": lang[m[1]], "words": words,
                        "start": "<%>" in t or m[3] == "@", "end": "<$>" in t})
    return out


def paragraphs(lines):
    out = []
    for sec in "AB":
        cur = None
        for l in lines:
            if l["sec"] != sec:
                continue
            if l["start"] or cur is None or cur[0]["page"] != l["page"]:
                cur = []
                out.append(cur)
            cur.append(l)
    return out


R.words = lambda text: text
R.paragraphs = paragraphs


def t653_lines():
    """T653's own tokens: every P line, <-> and <~> both split words."""
    lang, out = {}, []
    for raw in raw_lines("ZL"):
        head = HEAD.match(raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = LOCUS.match(raw)
        if not m or not lang.get(m[1]):
            continue
        t = re.sub(r"<!.*?>|<@[^>]*>", "", m[4]).replace("<%>", "").replace("<$>", "")
        t = clean(t.replace("<->", ".").replace("<~>", "."))
        out.append({"text": [w.replace(" ", "") for w in re.split(r"[.,]", t) if w.strip()]})
    return out


def lines_by_reading():
    out = {}
    for name in ("ZL", "IT", "GC"):
        out[name] = [dict(l, text=l["words"]) for l in load(name)]
    return out


def sequences(lines):
    return [tuple(cls(l["words"][0]) for l in p) for p in paragraphs(lines)]


class Formula(R.Formula):
    def detect(self, k, rng):
        base = list(self.slots)
        for members, _ in self.pools_all:
            vals = [base[i] for i in members]
            rng.shuffle(vals)
            for i, v in zip(members, vals):
                base[i] = v
        keep, self.slots = self.slots, base
        try:
            return super().detect(k, rng)
        finally:
            self.slots = keep

    def __init__(self, slots, info, edges):
        super().__init__(slots, info, edges)
        self.pools_all = self.pools


R.Formula = Formula


class Swaps(R.Swaps):
    """Movable lines are those of strata where both lengths vary."""

    def __init__(self, pairs):
        super().__init__(pairs)
        self.moving = [g for g in self.moving if len({self.up[i] for i in g}) > 1]
        self.movable = sorted(i for g in self.moving for i in g)


R.Swaps = Swaps


def t765_units(lines, sec):
    pairs = []
    for a, b in zip(lines, lines[1:]):
        if a["page"] != b["page"] or a["end"] or b["start"] or b["sec"] != sec:
            continue
        up, low = a["words"][0], b["words"][0]
        pairs.append((b["page"], cls(low), len(glyphs(up)), len(glyphs(low))))
    return pairs


R.t765_units = t765_units


def goal_mean(form, target, mean):
    """T661's weak plant keeps 30% of the planted excess over the null mean."""
    return target if form == "bin" else mean + 0.3 * (target - mean)


R.goal_mean = goal_mean


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    data = lines_by_reading()
    for part in sys.argv[2:]:
        if part == "t653":
            res = R.t653({"ZL": t653_lines()})
        elif part == "t661":
            res = R.t661({k: sequences(v) for k, v in data.items()})
        elif part == "t679":
            res = R.t679(data)
        else:
            res = R.t765(data)
        (out / f"{part}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
        print(part, "done", flush=True)


if __name__ == "__main__":
    main()

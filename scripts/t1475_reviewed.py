"""T1475: recount under the reviewed code's conventions, and the effect of each unstated step.
Usage: t1475_reviewed.py IVTFF_DIR {counts|steps}"""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1475_count as c

BASE = {"plain_words": True, "pages": True, "pool": True, "tilde": "", "strip": False}

def load(path, loader, opt):
    lang, lines = c.load(path, loader, opt["tilde"], "'" if opt["plain_words"] and not opt["strip"] else "")
    if opt["pages"]:  # folio pages only, which leaves out fRos
        lines = [(p, w) for p, w in lines if re.fullmatch(r"f\d+[rv]\d?", p)]
    if opt["plain_words"]:
        lines = [(p, [w for w in ws if re.fullmatch(r"[a-z]+", w)]) for p, ws in lines]
    return lang, lines

def rows_of(lang, lines, layout, opt):
    rows = c.words_of(lang, lines, set(layout))
    return [r for r in rows if len(r) >= 2] if opt["pool"] else rows

def relabel_pooled(rows, rng):
    return [r for r in ORIGINAL(rows, rng) if len(r) >= 2]

ORIGINAL = c.relabel

def one(rows, seed, kinds=("PP", "BP", "BB")):
    ids, pages, bench, pairs = c.build(rows)
    return c.stats(ids, pairs, c.grouped(pages, bench, range(len(ids))), kinds, c.NPERM,
                   random.Random(seed))

def counts(folder):
    out = {}
    c.relabel = relabel_pooled
    for loader in ("keep", "drop"):
        for name, fname in c.FILES.items():
            lang, lines = load(f"{folder}/{fname}", loader, BASE)
            for layout in ("AB", "A", "B"):
                rows = rows_of(lang, lines, layout, BASE)
                out[f"{loader} {name} {layout}"] = one(rows, f"1475 {name} {layout}")
                if layout == "AB":
                    out[f"{loader} {name} controls"] = c.controls(rows, f"1475 ctl {name}")
    return out

def steps(folder):
    """AB rows: the reviewed convention, then each step switched back on its own."""
    cases = {"reviewed": {}, "words with ? @ ' or capitals kept": {"plain_words": False},
             "fRos pages kept": {"pages": False}, "null pool all counted words": {"pool": False},
             "letters in {...} deleted": {"loader": "drop"}, "only t or k masked": {"mask": True}, "<~> breaks words": {"tilde": "."},
             "apostrophes removed and the word kept": {"strip": True}}
    out = {}
    words_of = c.words_of
    def letter_mask(lang, lines, layout):
        unit = re.compile(r"c[tkpf]h|[tkpf]")
        rows, full = [], words_of(lang, lines, layout)
        kept = [ws for p, ws in lines if lang.get(p) in layout]
        for row, ws in zip(full, kept):
            good = [w for w in ws if len(unit.findall(w)) == 1
                    and unit.findall(w)[0] in ("t", "k", "cth", "ckh")]
            rows.append([(p, b, i, re.sub("[tk]", "*", w)) for (p, b, i, _), w in zip(row, good)])
        return rows
    for case, change in cases.items():
        opt = {**BASE, **{k: v for k, v in change.items() if k in BASE}}
        c.words_of = letter_mask if change.get("mask") else words_of
        for name, fname in c.FILES.items():
            lang, lines = load(f"{folder}/{fname}", change.get("loader", "keep"), opt)
            res = one(rows_of(lang, lines, "AB", opt), f"1475 {name} AB")
            out[f"{case} | {name}"] = {
                "PP": res["PP"]["pairs"], "BP": res["BP"]["pairs"],
                "zPP": round(res["PP"]["z"], 2), "zBP": round(res["BP"]["z"], 2),
                "ratio": round(res["BP"]["D"] / res["PP"]["D"], 3)}
    return out

if __name__ == "__main__":
    print(json.dumps({"counts": counts, "steps": steps}[sys.argv[2]](sys.argv[1]), indent=1))

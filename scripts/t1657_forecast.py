"""T1657 step 1: count line-final sh/ch twin words with a next line, and forecast power.

No letter of a next line's first word is used. Method: results/t1657/plan.md.

Usage: t1657_forecast.py DL [OUT]
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

FILES = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
LINK, BAR, ALPHA = 0.07, 0.95, 0.05
BASE, OTHER_BASE = 0.176, (626 + 527) / (1799 + 2555)  # T775 later-line openers; T1652 within line


def word(units, table):
    """T1600's word rule: the word, or None when it is dropped."""
    native = "".join(units)
    native = re.sub(r"@\d{3};", "@", native)
    out = (iv.eva_word(units, table) if table else "".join(units)).replace("'", "")
    return None if "?" in out or "?" in native or "!" in native else out


def paragraph_lines(path, table):
    """Running-text paragraph loci (P types but titles) in file order."""
    meta = {}
    with open(path, encoding="utf-8") as f:
        for raw in f:
            head = t1600.HEADER.match(raw)
            if head:
                meta[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
                continue
            m = t1600.LOCUS.match(raw.rstrip("\n"))
            if not m or not m[4].startswith("P") or m[4] == "Pt":
                continue
            yield {"page": m[1], "locator": m[3], "start": "<%>" in m[5], "end": "<$>" in m[5],
                   "words": [word(u, table) for u in iv.tokens(m[5])[0]],
                   "lang": meta.get(m[1], {}).get("L", "?")}


def breaks(lines):
    """(paragraph number, line, next line) for each line break inside a paragraph."""
    paragraph, previous = 0, None
    for line in lines:
        same = (previous is not None and not previous["end"] and not line["start"]
                and line["page"] == previous["page"])
        if not same:
            paragraph += 1
        else:
            yield paragraph, previous, line
        previous = line


def units(found, pairs, locators=None):
    """(paragraph, twin, is sh, Currier language) per break whose last word is a twin."""
    side = {w: (t, s) for t, pair in enumerate(pairs) for s, w in enumerate(pair)}
    out = []
    for paragraph, line, following in found:
        last = line["words"][-1] if line["words"] else None
        if last not in side or not following["words"] or following["words"][0] is None:
            continue
        if sum(w is not None for w in line["words"]) < 4:
            continue
        if locators and (line["locator"] not in locators or following["locator"] not in locators):
            continue
        t, sh = side[last]
        out.append((paragraph, t, sh, line["lang"]))
    return out


def twin_counts(rows):
    """twin -> [ch units, sh units]."""
    out = {}
    for _, t, sh, _ in rows:
        out.setdefault(t, [0, 0])[sh] += 1
    return dict(sorted(out.items()))


def power(rows, base, pooled=False):
    """Normal approximation to the share of planted copies whose 95% interval lies above 0."""
    table = twin_counts(rows)
    if pooled:
        table = {0: [sum(c[0] for c in table.values()), sum(c[1] for c in table.values())]}
    both = [c for c in table.values() if c[0] and c[1]]
    total = sum(c[0] + c[1] for c in both)
    after_sh = base + LINK
    variance = sum(((ch + sh) / total) ** 2 * (after_sh * (1 - after_sh) / sh + base * (1 - base) / ch)
                   for ch, sh in both)
    se = math.sqrt(variance)
    normal = NormalDist()
    return {"used": total, "sh": sum(c[1] for c in both), "ch": sum(c[0] for c in both), "twins": len(both),
            "se": se, "power": normal.cdf(LINK / se - normal.inv_cdf(1 - ALPHA / 2))}


def needed(rows, base):
    """Units needed for the bar at the observed sh share, with all units in one twin."""
    share = sum(r[2] for r in rows) / len(rows)
    normal = NormalDist()
    z = normal.inv_cdf(1 - ALPHA / 2) + normal.inv_cdf(BAR)
    after_sh = base + LINK
    unit = after_sh * (1 - after_sh) / share + base * (1 - base) / (1 - share)
    return math.ceil(unit * (z / LINK) ** 2)


def check(dl, name, table, lines):
    """The word rule gives T1600's lines back on @P and +P lines."""
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        theirs = Counter(tuple(words) for _, _, words in t1600.load(f, table))
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        titles = [raw for raw in f if (m := t1600.LOCUS.match(raw.rstrip("\n"))) and m[4] == "Pt"]
    theirs -= Counter(tuple(words) for _, _, words in t1600.load(titles, table))
    ours = Counter(kept for line in lines if line["locator"] in ("@", "+")
                   for kept in [tuple(w for w in line["words"] if w is not None)] if len(kept) >= 4)
    assert ours == theirs, name
    toy = [{"page": "a", "end": False, "start": True}, {"page": "a", "end": True, "start": False},
           {"page": "a", "end": False, "start": False}, {"page": "b", "end": False, "start": False}]
    assert [p for p, _, _ in breaks(toy)] == [1]


def main():
    dl = sys.argv[1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "results" / "t1657"
    out.mkdir(parents=True, exist_ok=True)
    twins = json.loads((ROOT / "results" / "t1652" / "twins.json").read_text())
    data = {}
    for name, filename in FILES.items():
        table = t442_load.tables()["GC"] if name == "GC2a" else None
        lines = list(paragraph_lines(Path(dl) / "ivtff" / filename, table))
        check(dl, name, table, lines)
        found = list(breaks(lines))
        pairs = [(a, b) for a, b, _, _ in twins[name]]
        rows = units(found, pairs)
        narrow = units(found, pairs, locators=("@", "+"))
        data[name] = {
            "breaks": len(found), "units": len(rows), "sh": sum(r[2] for r in rows),
            "ch": sum(1 - r[2] for r in rows), "paragraphs": len({r[0] for r in rows}),
            "currier": {lang: [sum(1 for r in rows if r[3] == lang and r[2] == s) for s in (1, 0)]
                        for lang in sorted({r[3] for r in rows})},
            "deciding": power(rows, BASE),
            "other": {"q base .265": power(rows, OTHER_BASE), "pooled shares": power(rows, BASE, pooled=True),
                      "@P and +P lines only": power(narrow, BASE)},
            "needed": needed(rows, BASE),
        }
    (out / "forecast.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    md = ["# T1657 counts and power forecast", "",
          "Counts only. No letter of a next line's first word is used.", "",
          "| Reading | Breaks in paragraphs | Units | sh / ch | Paragraphs | Currier A sh / ch | "
          "Currier B sh / ch |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, d in data.items():
        a, b = (d["currier"].get(lang, [0, 0]) for lang in "AB")
        md.append(f"| {name} | {d['breaks']} | {d['units']} | {d['sh']} / {d['ch']} | {d['paragraphs']} | "
                  f"{a[0]} / {a[1]} | {b[0]} / {b[1]} |")
    md += ["", f"Planted gap +.07. Bar: expected share of copies with an interval above 0 at least {BAR}.", "",
           "| Reading | Form | Twins with both | Units used | sh / ch | Standard error | Expected share | "
           "Units needed |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name, d in data.items():
        forms = {"deciding" if name == "IT2a" else "exploratory": d["deciding"], **d["other"]}
        for form, f in forms.items():
            want = str(d["needed"]) if f is d["deciding"] else "-"
            md.append(f"| {name} | {form} | {f['twins']} | {f['used']} | {f['sh']} / {f['ch']} | "
                      f"{f['se']:.4f} | {f['power']:.4f} | {want} |")
    (out / "forecast.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()

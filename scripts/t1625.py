"""T1625: do labels choose between ch/sh, o/qo and t/k like line starts? Method: results/t1625/plan.md.

Usage: python3.14 -I -B scripts/t1625.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import random
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

FILES = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
GLYPH_PAIRS = ("ch", "o", "t")
LABEL = {"ch": "ch / sh", "o": "o / qo", "t": "t / k"}
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
LABEL_LOCUS = re.compile(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?L\w?>\s*(.*)")  # as T094
HEADER = re.compile(r"<(f\w+)>\s*<!(.*)>")
MIN_LABEL, MIN_MID = 5, 30
SEED, RESAMPLES, DRAWS, BAR, GAP = 1625, 1000, 20, 18, 0.02


def word_of(units, table):
    native = re.sub(r"@\d{3};", "@", "".join(units))
    word = (iv.eva_word(units, table) if table else "".join(units)).replace("'", "")
    return None if "?" in word or "?" in native or "!" in native else word


def load(raw_lines, table):
    """(page -> section, paragraph lines as (page, words), labels as (page, word, words in the locus))."""
    section, paragraphs, labels = {}, [], []
    for raw in raw_lines:
        h = HEADER.match(raw)
        if h:
            section[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("I", "?")
            continue
        raw = raw.rstrip("\n")
        label = LABEL_LOCUS.match(raw)
        if label:
            words = [word_of(u, table) for u in iv.tokens(label[2])[0]]
            words = [w for w in words if w is not None and re.fullmatch(r"[a-z]+", w)]
            labels += [(label[1], w, len(words)) for w in words]
            continue
        m = LOCUS.match(raw)
        if m and m[3] in "@+" and m[4].startswith("P"):
            words = [w for w in (word_of(u, table) for u in iv.tokens(m[5])[0]) if w is not None]
            if len(words) >= 4:
                paragraphs.append((m[1], words))
    return section, paragraphs, labels


def read(dl, name):
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        return load(f, table)


def partners(glyph, word):
    if glyph == "ch":
        return ["sh" + word[2:]] if word.startswith("ch") else []
    if glyph == "o":
        return ["q" + word] if word.startswith("o") else []
    return [word[:i] + "k" + word[i + 1:] for i, c in enumerate(word) if c == "t"]


def twins(mid, lab):
    def enters(w):
        return mid[w] >= MIN_MID and lab[w] >= MIN_LABEL
    return {g: sorted({(a, b) for a in mid if enters(a) for b in partners(g, a) if enters(b)})
            for g in GLYPH_PAIRS}


def twin_lists(data):
    _, paragraphs, labels = data
    mid = Counter(w for _, words in paragraphs for w in words[1:-1])
    return twins(mid, Counter(w for _, w, _ in labels))


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def run_pairs(dl, out):
    lists = {name: twin_lists(read(dl, name)) for name in FILES}
    dump(out, "pairs.json", lists)
    md = ["# T1625 twins that enter", "",
          f"Both forms have at least {MIN_LABEL} label tokens and {MIN_MID} mid-line tokens. "
          "Type counts only; no position and no label share is computed."]
    for name, per_pair in lists.items():
        md += ["", f"## {name}" + (" (deciding)" if name == "IT2a" else " (exploratory)"), "",
               "| Pair | Twins | List |", "|---|---:|---|"]
        md += [f"| {LABEL[g]} | {len(v)} | " + (", ".join(f"`{a}`/`{b}`" for a, b in v) or "none") + " |"
               for g, v in per_pair.items()]
    (out / "pairs.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def cells(data, pairs):
    """page -> per twin [label A, label n, left A, left n, right A, right n, mid A, mid n]."""
    _, paragraphs, labels = data
    pages = {p: [[0] * 8 for _ in pairs] for p in sorted({p for p, _ in paragraphs} | {p for p, _, _ in labels})}
    for page, word, _ in labels:
        for cell, (a, b) in zip(pages[page], pairs):
            if word in (a, b):
                cell[0] += word == a
                cell[1] += 1
    for page, words in paragraphs:
        n = len(words)
        for i in range(1, n - 1):
            for cell, (a, b) in zip(pages[page], pairs):
                if words[i] not in (a, b):
                    continue
                for at, wanted in ((2, 3 * i <= n - 1), (4, 3 * i >= 2 * (n - 1)), (6, True)):
                    if wanted:
                        cell[at] += words[i] == a
                        cell[at + 1] += 1
    return pages


def add(pages, chosen):
    out = [[0] * 8 for _ in next(iter(pages.values()))]
    for p in chosen:
        for total, cell in zip(out, pages[p]):
            for i, v in enumerate(cell):
                total[i] += v
    return out


def shares(total):
    """Label-weighted A shares (label, left, right, all mid-line), or None with no usable twin."""
    used = [c for c in total if c[1] and c[3] and c[5]]
    weight = sum(c[1] for c in used)
    if not weight:
        return None
    return [sum(c[1] * c[k] / c[k + 1] for c in used) / weight for k in (0, 2, 4, 6)]


def position(total):
    s = shares(total)
    if s is None or abs(s[2] - s[1]) < 1e-12:
        return None
    return (s[0] - s[1]) / (s[2] - s[1])


def resamples(names):
    rnd = random.Random(SEED)
    return [Counter(rnd.choices(names, k=len(names))) for _ in range(RESAMPLES)]


def interval(pages, samples):
    """(low, high, resamples with no L)."""
    values, undefined = [], 0
    for sample in samples:
        total = [[0] * 8 for _ in next(iter(pages.values()))]
        for p, times in sample.items():
            for t, cell in zip(total, pages[p]):
                for i, v in enumerate(cell):
                    t[i] += times * v
        value = position(total)
        if value is None:
            undefined += 1
        else:
            values.append(value)
    values.sort()
    low = sorted([float("-inf")] * undefined + values)[24]
    high = sorted(values + [float("inf")] * undefined)[974]
    return low, high, undefined


def replaced(pages, pools, rnd):
    """A copy whose label tokens are drawn from pools[twin] = (A tokens, all tokens)."""
    out = {}
    for p, row in pages.items():
        out[p] = []
        for cell, (a, n) in zip(row, pools):
            cell = list(cell)
            cell[0] = sum(rnd.randrange(n) < a for _ in range(cell[1]))
            out[p].append(cell)
    return out


def finite(v):
    return v if v is None or abs(v) != float("inf") else str(v)


def passes(low, high, target):
    return low <= target <= high and not low <= 0.5 <= high


def run_control(dl, out):
    stored = json.loads((out / "pairs.json").read_text())
    result = {}
    for name in FILES:
        data = read(dl, name)
        lists = twin_lists(data)
        if {g: [list(p) for p in v] for g, v in lists.items()} != stored[name]:
            raise ValueError("committed twin list differs from the loader")
        result[name] = {}
        for g, pairs in lists.items():
            if not pairs:
                result[name][g] = {"twins": 0, "passed": False}
                continue
            pages = cells(data, pairs)
            samples = resamples(list(pages))
            total = add(pages, pages)
            row = {"twins": len(pairs)}
            for arm, at, target in (("left", 2, 0.0), ("right", 4, 1.0)):
                pools = [(c[at], c[at + 1]) for c in total]
                draws = []
                for k in range(DRAWS):
                    copy = replaced(pages, pools, random.Random(f"{SEED}:{name}:{arm}:{g}:{k}"))
                    low, high, undefined = interval(copy, samples)
                    draws.append({"L": finite(position(add(copy, copy))), "low": finite(low), "high": finite(high),
                                  "undefined": undefined, "includes_target": low <= target <= high,
                                  "excludes_half": not low <= 0.5 <= high, "pass": passes(low, high, target)})
                row[arm] = {"passes": sum(d["pass"] for d in draws),
                            "includes_target": sum(d["includes_target"] for d in draws),
                            "excludes_half": sum(d["excludes_half"] for d in draws), "draws": draws}
            row["passed"] = min(row["left"]["passes"], row["right"]["passes"]) >= BAR
            result[name][g] = row
    dump(out, "control.json", result)
    md = ["# T1625 controls", "",
          "Labels replaced by mid-line tokens of the same twins. Counts are of 20 draws; the bar is 18.", "",
          "| Transcription | Pair | Twins | Drawn from | Includes target | Excludes 0.5 | Both | Gate |",
          "|---|---|---:|---|---:|---:|---:|---|"]
    for name, rows in result.items():
        for g, r in rows.items():
            gate = "passes" if r["passed"] else "undecided"
            if not r["twins"]:
                md.append(f"| {name} | {LABEL[g]} | 0 | - | - | - | - | {gate} (no twin) |")
                continue
            md += [f"| {name} | {LABEL[g]} | {r['twins']} | {arm} third | {r[arm]['includes_target']} | "
                   f"{r[arm]['excludes_half']} | {r[arm]['passes']} | {gate} |" for arm in ("left", "right")]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def verdict(rows):
    """rows: glyph -> {decidable, gap, L, low, high}; gap is None for a pair with no twin."""
    decidable = [r for r in rows.values() if r["decidable"]]
    if len(decidable) < 2 or any(r["gap"] is not None and r["gap"] < GAP for r in rows.values()):
        return "undecided"
    if sum(r["L"] < 0.5 and not r["low"] <= 0.5 <= r["high"] for r in decidable) >= 2:
        return "supported"
    if sum(r["L"] >= 0.5 and not r["low"] <= 0 <= r["high"] for r in decidable) >= 2:
        return "refuted"
    return "mixed"


def shape(glyph, word):
    """'A', 'B' or None: the side of a twin-shaped word."""
    if glyph == "ch":
        return "A" if word.startswith("ch") else "B" if word.startswith("sh") else None
    if glyph == "o":
        return "A" if word.startswith("o") else "B" if word.startswith("qo") else None
    return "A" if "t" in word else "B" if "k" in word else None


def label_counts(data, lists):
    section, _, labels = data
    out = {}
    for g, pairs in lists.items():
        entering = [("A", a) for a, _ in pairs] + [("B", b) for _, b in pairs]
        rows = {}
        for page, word, _ in labels:
            key = section.get(page, "?")
            row = rows.setdefault(key, {"A": 0, "B": 0, "twin A": 0, "twin B": 0})
            side = shape(g, word)
            if side:
                row[side] += 1
            for s, w in entering:
                if w == word:
                    row[f"twin {s}"] += 1
        out[g] = rows
    return out


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    result = {}
    for name in FILES:
        data = read(dl, name)
        lists = twin_lists(data)
        rows = {}
        for g, pairs in lists.items():
            row = {"twins": len(pairs), "decidable": control[name][g]["passed"], "gap": None}
            if pairs:
                pages = cells(data, pairs)
                total = add(pages, pages)
                label, left, right, mid = shares(total)
                row.update(left=left, right=right, gap=right - left, mid=mid,
                           L_mid=(mid - left) / (right - left) if right != left else None,
                           weights=[c[1] for c in total], left_tokens=[c[3] for c in total],
                           right_tokens=[c[5] for c in total])
            if row["decidable"]:
                samples = resamples(list(pages))
                low, high, undefined = interval(pages, samples)
                row.update(label=label, L=position(total), low=finite(low), high=finite(high), undefined=undefined)
                single = (data[0], data[1], [x for x in data[2] if x[2] == 1])
                one = cells(single, pairs)
                low1, high1, _ = interval(one, resamples(list(one)))
                row["one_word"] = {"L": finite(position(add(one, one))), "low": finite(low1), "high": finite(high1),
                                   "label_tokens": sum(c[1] for c in add(one, one))}
            rows[g] = row
        judged = {g: {**r, "L": r.get("L"), "low": float(r.get("low", 0)), "high": float(r.get("high", 0))}
                  for g, r in rows.items()}
        result[name] = {"pairs": rows, "verdict": verdict(judged), "labels": label_counts(data, lists),
                        "label_tokens": len(data[2]), "one_word_tokens": sum(x[2] == 1 for x in data[2]),
                        "paragraph_lines": len(data[1])}
    dump(out, "score.json", result)

    def f(v):
        return "-" if v is None else v if isinstance(v, str) else f"{v:+.3f}"
    md = ["# T1625 score", "", f"Verdict (IT2a): **{result['IT2a']['verdict']}**."]
    for name, r in result.items():
        md += ["", f"## {name}" + ("" if name == "IT2a" else " (exploratory)"), "",
               f"{r['label_tokens']:,} label tokens ({r['one_word_tokens']:,} from one-word loci), "
               f"{r['paragraph_lines']:,} paragraph lines.", "",
               "| Pair | Twins | Label tokens | Left share | Right share | Gap | Label share | L | 95% interval | "
               "All mid-line L |", "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|"]
        for g, p in r["pairs"].items():
            span = f"{f(p['low'])} to {f(p['high'])}" if "low" in p else "not scored"
            md.append(f"| {LABEL[g]} | {p['twins']} | {sum(p.get('weights', []))} | {f(p.get('left'))} | "
                      f"{f(p.get('right'))} | {f(p.get('gap'))} | {f(p.get('label'))} | {f(p.get('L'))} | {span} | "
                      f"{f(p.get('L_mid'))} |")
        md += ["", "### Label tokens by section", "",
               "`A` and `B` count every label word of the pair's shape; `twin A` and `twin B` only the twins "
               "that enter.", "", "| Pair | Section | A | B | twin A | twin B |", "|---|---|---:|---:|---:|---:|"]
        for g, sections in r["labels"].items():
            for key in sorted(sections):
                c = sections[key]
                md.append(f"| {LABEL[g]} | {key} | {c['A']} | {c['B']} | {c['twin A']} | {c['twin B']} |")
            total = Counter()
            for c in sections.values():
                total.update(c)
            md.append(f"| {LABEL[g]} | all | {total['A']} | {total['B']} | {total['twin A']} | {total['twin B']} |")
    (out / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def check(dl, out):
    toy = ["<f1r>      <! $I=H>", "<f1r.1,@P0>  <%>x.chy.a.shy.b.c.x<$>", "<f1r.2,@Lp>  chy.shy<->ch?y",
           "<f1r.3,&L0>  [a:b]{ch}y"]
    data = load(toy, None)
    assert data[0] == {"f1r": "H"} and data[2] == [("f1r", "chy", 2), ("f1r", "shy", 2), ("f1r", "achy", 1)]
    pages = cells(data, [("chy", "shy")])
    assert pages["f1r"] == [[1, 2, 1, 1, 0, 0, 1, 2]], pages
    assert shares([[1, 2, 1, 1, 0, 0, 1, 2]]) is None
    assert position([[3, 4, 3, 4, 1, 4, 2, 4]]) == 0 and position([[1, 4, 3, 4, 1, 4, 2, 4]]) == 1
    assert passes(-0.1, 0.4, 0.0) and not passes(-0.1, 0.6, 0.0) and passes(0.6, 1.2, 1.0)
    assert [partners("t", "tot"), partners("o", "ol"), partners("ch", "chy")] == [["kot", "tok"], ["qol"], ["shy"]]
    row = {"decidable": True, "gap": 0.1, "L": 0.1, "low": -0.2, "high": 0.3}
    assert verdict({"ch": row, "o": row, "t": row}) == "supported"
    assert verdict({"ch": row, "o": {**row, "decidable": False, "gap": 0.01}, "t": row}) == "undecided"
    high = {**row, "L": 0.9, "low": 0.7, "high": 1.2}
    assert verdict({"ch": high, "o": high, "t": row}) == "refuted"
    assert verdict({"ch": high, "o": row, "t": {**row, "decidable": False, "gap": None}}) == "mixed"
    # the GC2a loader must give T1607's twin list at its own thresholds
    theirs = subprocess.run(["git", "-C", str(ROOT), "show", "origin/runs/i1210-t1607:results/t1607/pairs.json"],
                            check=True, capture_output=True, text=True).stdout
    mid = Counter(w for _, words in read(dl, "GC2a")[1] for w in words[1:-1])
    for g in GLYPH_PAIRS:
        own = sorted({(a, b) for a in mid if mid[a] >= MIN_MID for b in partners(g, a) if mid[b] >= MIN_MID})
        assert [[a, b, mid[a], mid[b]] for a, b in own] == json.loads(theirs)["GC2a"]["pairs"][g], g
    print("check passed; GC2a mid-line twin counts match T1607")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1625"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "check": check, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()

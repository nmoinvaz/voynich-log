"""T1381 under T188's conventions, read after the blind counts: checks and one-step effects."""
import argparse
import csv
import html
import json
import math
import random
import re
import statistics
import unicodedata
from collections import Counter
from pathlib import Path

DRAWS = 20
INFO_DRAWS = 200
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
REVIEWED = {"filter": "letters", "braces": "keep", "tilde": "remove", "group": "page",
            "page_id": "numbered", "widths": "glyphs", "scale": 5.4 / 4.4, "cut": 60000,
            "block": 25, "wrap_seed": 4, "nonfinal": True, "reps": 5}
# one reviewed step swapped for the plan's choice or the nearest alternative
TOGGLES = {
    "word filter: keep every word, drop pairs holding ?": {"filter": "plan"},
    "<~> separates words": {"tilde": "break"},
    "across pairs within a paragraph only": {"group": "paragraph"},
    "pages without a folio number kept": {"page_id": "any"},
    "{...} deleted (loader before T155)": {"braces": "drop"},
    "widths in EVA letters": {"widths": "letters"},
    "widths not scaled by 5.4/4.4": {"scale": 1.0},
    "Latin cut at 30,000 words": {"cut": 30000},
    "Latin blocks of 10 lines": {"block": 10},
    "one shuffle per draw": {"reps": 1},
    "widths from every line, last lines too": {"nonfinal": False},
    "Latin widths drawn with seed 5": {"wrap_seed": 5},
}


def parse(path, opt):
    """Lines of P loci as (lang, page, words, paragraph start)."""
    lang, out = {}, []
    folio = r"f\d+[rv]\d?" if opt["page_id"] == "numbered" else r"f\w+"
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        head = re.match(rf"<({folio})>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(rf"<({folio})\.\w+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if opt["tilde"] == "break":
            t = t.replace("<~>", ".")
        start = "<%>" in t or m[2] == "@"
        if opt["braces"] == "keep":
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        else:
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        words = [w for w in t.replace(",", ".").split(".") if w]
        if opt["filter"] == "letters":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((lang.get(m[1]), m[1], words, start, number))
    return out


def grouped(lines, L, by):
    out, last = [], None
    for lang, page, words, start, _ in lines:
        if lang != L:
            continue
        if not out or page != last or (by == "paragraph" and start):
            out.append([])
        out[-1].append(words)
        last = page
    return out


def bible(path, cut):
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", path.read_text(encoding="utf-8"), re.S):
        text = unicodedata.normalize("NFC", html.unescape(seg).lower())
        words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        if len(words) >= cut:
            break
    return words[:cut]


def wrap(words, widths, rnd, opt):
    lines, cur, used = [], [], 0
    limit = rnd.choice(widths) * opt["scale"]
    for w in words:
        if cur and used + len(w) > limit:
            lines.append(cur)
            cur, used = [], 0
            limit = rnd.choice(widths) * opt["scale"]
        cur.append(w)
        used += len(w)
    return [lines[i:i + opt["block"]] for i in range(0, len(lines), opt["block"])]


def texts(dl, opt, rnd):
    lines = parse(dl / "ivtff/ZL3b-n.txt", opt)
    size = (lambda w: len(GLYPH.findall(w))) if opt["widths"] == "glyphs" else len
    widths = [sum(map(size, line)) for L in "AB" for para in grouped(lines, L, "paragraph")
              for line in (para[:-1] if opt["nonfinal"] else para)]
    out = {"Latin": wrap(bible(dl / "bible/Latin.xml", opt["cut"]), widths, rnd, opt)}
    for L in "AB":
        out[L] = grouped(lines, L, opt["group"])
    return out


def pairs(groups):
    within = [p for g in groups for line in g for p in zip(line, line[1:]) if "?" not in p[0] + p[1]]
    across = [(x[-1], y[0]) for g in groups for x, y in zip(g, g[1:])
              if "?" not in x[-1] + y[0]]
    return within, across


def mi(sample):
    n = len(sample)
    a = Counter(x for x, _ in sample)
    b = Counter(y for _, y in sample)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(sample).items())


def excess(sample, reps):
    first = [a for a, _ in sample]
    shuffled = 0
    for seed in range(reps):
        second = [b for _, b in sample]
        random.Random(seed).shuffle(second)
        shuffled += mi(list(zip(first, second)))
    return mi(sample) - shuffled / reps


def measure(within, across, rnd, draws, reps):
    n = min(len(across), len(within))
    ea = [excess(rnd.sample(across, n), reps) for _ in range(draws)]
    ew = [excess(rnd.sample(within, n), reps) for _ in range(draws)]
    a, w = sum(ea) / draws, sum(ew) / draws
    sa, sw = (statistics.stdev(x) / math.sqrt(draws) for x in (ea, ew))
    return {"pairs_across": len(across), "excess_across": a, "se_across": sa,
            "excess_within": w, "se_within": sw, "ratio": a / w,
            "se_ratio": math.sqrt(sa ** 2 / w ** 2 + a ** 2 * sw ** 2 / w ** 4)}


def run(dl, opt, seed, draws):
    """seed None replays T188's own single stream; otherwise only the Latin widths use its seed."""
    stream = random.Random(opt["wrap_seed"])
    out = {}
    for name, groups in texts(dl, opt, stream).items():
        rnd = stream if seed is None else random.Random(f"t1381-{seed}-{name}")
        out[name] = measure(*pairs(groups), rnd, draws, opt["reps"])
    return out


TARGETS = {  # T188 report value, half of the last printed digit (0 = exact count)
    "Latin": {"pairs_across": (6803, 0), "excess_across": (0.178, .0005),
              "excess_within": (0.163, .0005), "ratio": (1.09, .005)},
    "A": {"pairs_across": (1443, 0), "excess_across": (-0.001, .0005),
          "excess_within": (0.033, .0005), "ratio": (-0.03, .005)},
    "B": {"pairs_across": (2384, 0), "excess_across": (0.016, .0005),
          "excess_within": (0.058, .0005), "ratio": (0.28, .005)},
}
SE = {"excess_across": "se_across", "excess_within": "se_within", "ratio": "se_ratio"}


def checks(result):
    rows = []
    for text, targets in TARGETS.items():
        for key, (target, half) in targets.items():
            got = result[text][key]
            tol = 4 * math.sqrt(2) * result[text][SE[key]] + half if half else 0
            rows.append([f"{text} {key}", target, got, tol, abs(got - target) <= tol])
    call = {t: result[t]["ratio"] for t in TARGETS}
    holds = call["A"] <= .5 and call["B"] <= .5 and call["Latin"] >= .8
    rows.append(["call: A, B <= .5 and Latin >= .8", "lines are units",
                 "lines are units" if holds else "not met", "", holds])
    return rows


def number(x):
    return f"{x:.6f}" if isinstance(x, float) else x


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows([[number(v) for v in row] for row in rows])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    dropped = {**REVIEWED, "braces": "drop"}

    judged = run(args.dl, REVIEWED, "judge", DRAWS)
    rows = checks(judged)
    write(args.out / "checks.csv", ["name", "T188", "recount", "tolerance", "pass"], rows)

    loaders = {}
    for loader, opt in (("committed, braces kept", REVIEWED), ("before T155, braces deleted", dropped)):
        loaders[loader] = {"own draws": run(args.dl, opt, "judge", DRAWS),
                           "T188 seeds": run(args.dl, opt, None, DRAWS)}
    keys = ["pairs_across", "excess_across", "excess_within", "ratio"]
    write(args.out / "loaders.csv", ["loader", "draws", "text", *keys],
          [[loader, kind, text, *(row[k] for k in keys)]
           for loader, kinds in loaders.items() for kind, result in kinds.items()
           for text, row in result.items()])

    effects = []
    for name, change in {"none (T188 as read)": {}, **TOGGLES}.items():
        result = run(args.dl, {**REVIEWED, **change}, "effect", INFO_DRAWS)
        effects.append([name, *(result[t][k] for t in TARGETS for k in ("pairs_across", "ratio"))])
    write(args.out / "effects.csv",
          ["step swapped", "Latin pairs", "Latin ratio", "A pairs", "A ratio", "B pairs", "B ratio"],
          effects)
    (args.out / "reviewed.json").write_text(
        json.dumps({"judged": judged, "loaders": loaders}, indent=1) + "\n")
    for name in ("checks.csv", "loaders.csv", "effects.csv"):
        print((args.out / name).read_text())


if __name__ == "__main__":
    main()

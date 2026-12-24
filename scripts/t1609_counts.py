"""T1609: line-overlap ratios on equal samples, built from the reports only.

usage: t1609_counts.py ZL3B LATIN_DIR OUT_JSON
"""
import csv
import hashlib
import json
import pathlib
import random
import re
import sys

PAGE_RE = re.compile(r"^<(f[^.>]+)>")
LOCUS_RE = re.compile(r"^<([^.>]+)\.[^,>]+,(..)(.)[^>]*>\s*(.*)$")
FOLIO_RE = re.compile(r"^f\d+[rv]\d*$")
CAP = 12000
WINDOWS = 20


def voynich(path):
    """Pages in file order, each a list of lines, each a list of words."""
    pages = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS_RE.match(raw)
        if not m:
            continue
        page, kind, text = m[1], m[2], m[4]
        if not FOLIO_RE.match(page) or kind[1] != "P":
            continue
        text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"<[^>]*>", "", text)
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]
        if words:
            pages.setdefault(page, []).append(words)
    return list(pages.values())


def macer(latin):
    corpus = json.loads((latin / "corpus.json").read_text(encoding="utf-8"))
    pages = {}
    with (latin / "vers.tsv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            first, last = int(row["premier_mot_notice"]), int(row["dernier_mot_notice"])
            words = corpus[row["titre"]][first - 1:last]
            pages.setdefault(row["titre"], []).append(words)
    return list(pages.values())


def stand_in_gazetteer(records=2882, per_page=30, seed=0):
    rng = random.Random(seed)
    lon, lat = 60, 40
    lines = []
    for i in range(records):
        lon += rng.choice((-1, 0, 1))
        lat += rng.choice((-1, 0, 1))
        lines.append([f"place{i}", str(lon), str(rng.randrange(0, 60, 5)),
                      str(lat), str(rng.randrange(0, 60, 5))])
    return [lines[i:i + per_page] for i in range(0, records, per_page)]


def size(pages):
    return sum(len(line) for page in pages for line in page)


def window(pages, start, length, partial="truncate"):
    """Tokens start .. start+length-1, keeping pages and lines.

    partial says what to do with a line that crosses an end: truncate, drop or keep.
    """
    out, pos, end = [], 0, start + length
    for page in pages:
        lines = []
        for line in page:
            lo, hi = pos, pos + len(line)
            pos = hi
            if hi <= start or lo >= end:
                continue
            if lo < start or hi > end:
                if partial == "drop":
                    continue
                if partial == "truncate":
                    line = line[max(start - lo, 0):end - lo]
            lines.append(line)
        if lines:
            out.append(lines)
    return out


def overlap(pages, shared_over_smaller=False):
    near_sum = far_sum = 0.0
    near_n = far_n = 0
    for page in pages:
        sets = [set(line) for line in page]
        for i, a in enumerate(sets):
            for j in range(i + 1, len(sets)):
                d = j - i
                if 1 < d < 6:
                    continue
                b = sets[j]
                shared = len(a & b)
                value = shared / (min(len(a), len(b)) if shared_over_smaller else len(a | b))
                if d == 1:
                    near_sum += value
                    near_n += 1
                else:
                    far_sum += value
                    far_n += 1
    return {"ratio": (near_sum / near_n) / (far_sum / far_n), "near": near_sum / near_n,
            "far": far_sum / far_n, "near_pairs": near_n, "far_pairs": far_n}


def call(v, m, g, tie=0.01):
    to_macer, to_gaz = abs(v - m), abs(v - g)
    if abs(to_macer - to_gaz) <= tie:
        return "undecided"
    return "holds" if to_macer < to_gaz else "fails"


def measure(streams, cap=CAP, partial="truncate", rounding=False):
    lengths = {name: size(p) for name, p in streams.items()}
    n = min(cap, *lengths.values())
    full = {name: overlap(p) for name, p in streams.items()}
    cut = {name: overlap(window(p, 0, n, partial)) for name, p in streams.items()}
    starts = {name: [i * (lengths[name] - n) // (WINDOWS - 1) for i in range(WINDOWS)]
              for name in streams}
    ratios = {name: [overlap(window(p, s, n, partial))["ratio"] for s in starts[name]]
              for name, p in streams.items()}
    v, m, g = (ratios[k] for k in ("voynich", "macer", "gazetteer"))
    paired = [call(*t) for t in zip(v, m, g)]
    combos = [call(a, b, c) for a in v for b in m for c in g]
    judged = [round(cut[k]["ratio"], 2) if rounding else cut[k]["ratio"]
              for k in ("voynich", "macer", "gazetteer")]
    shares = lambda calls: {k: calls.count(k) for k in ("holds", "fails", "undecided")}
    return {
        "lengths": lengths, "n": n, "full": full, "cut": cut,
        "distance_cut": {"macer": abs(judged[0] - judged[1]), "gazetteer": abs(judged[0] - judged[2])},
        "distance_full": {k: abs(full["voynich"]["ratio"] - full[k]["ratio"])
                          for k in ("macer", "gazetteer")},
        "call_cut": call(*judged),
        "call_full": call(*(full[k]["ratio"] for k in ("voynich", "macer", "gazetteer"))),
        "starts": starts, "window_ratios": ratios, "window_calls": paired,
        "window_shares": shares(paired), "combo_shares": shares(combos),
    }


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(zl, latin, out):
    zl, latin = pathlib.Path(zl), pathlib.Path(latin)
    streams = {"voynich": voynich(zl), "macer": macer(latin), "gazetteer": stand_in_gazetteer()}
    result = measure(streams)
    result["inputs"] = {p.name: sha256(p) for p in (zl, latin / "corpus.json", latin / "vers.tsv")}
    pathlib.Path(out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print("lengths", result["lengths"], "N", result["n"])
    for name in streams:
        ratios = result["window_ratios"][name]
        print(f"{name:10} full {result['full'][name]['ratio']:.4f} cut {result['cut'][name]['ratio']:.4f} "
              f"windows {min(ratios):.3f}..{max(ratios):.3f}")
    print("call cut", result["call_cut"], "windows", result["window_shares"],
          "combos", result["combo_shares"])


if __name__ == "__main__":
    main(*sys.argv[1:])

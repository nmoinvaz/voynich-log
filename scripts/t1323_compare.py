"""Judge the committed recount against results/t219.md, then replay the reviewed code.
Run only after recount.json is committed, since it imports scripts/t219_core.py."""
import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import t1323_recount as R  # noqa: E402

COLUMNS = {2: "first", 3: "last", 4: "both", 5: "first2"}
DECIDING = {("all", k) for k in ("whole.excess", "first.ratio", "last.ratio", "both.ratio",
                                 "first2.ratio")}
DECIDING |= {("nocopy", "both.ratio"), ("nocopy", "first.ratio")}
DATA = "dl/ivtff/ZL3b-n.txt"


def published():
    """(section, arm, key) -> (printed text, report line)."""
    out = {}
    arm = "all"
    for number, line in enumerate(open(ROOT / "results/t219.md", encoding="utf-8"), 1):
        if "near-copy pairs" in line:
            arm = "nocopy"
        m = re.match(r"\| Voynich ([AB]) \|(.*)\|", line)
        if not m:
            continue
        cells = [c.strip() for c in m.group(2).split("|")]
        out[m.group(1), arm, "whole.excess"] = (cells[0], number)
        for column, name in COLUMNS.items():
            out[m.group(1), arm, name + ".ratio"] = (cells[column - 1], number)
    assert len(out) == 20
    return out


def digits(text):
    return len(text.split(".")[1])


def reviewed(research, dl):
    import mx
    import t219_core as T
    import anomaly_map
    mx.setup(str(research), str(dl))
    out = {}
    for s in R.SECTIONS:
        pages = T.structure(s)
        rows = [[tuple(w) for w in ln] for pg in pages for para in pg for ln in para]
        pairs = T.pairs_in_lines(pages)
        kept = [(a, b) for a, b in pairs if a != b and not anomaly_map.one_off(a, b)]
        values = {}
        for arm, fn in (("all", T.ratios), ("nocopy", T.ratios_no_repeats)):
            base, ratios = fn(pages)
            values[arm] = {"whole.excess": base}
            for name, v in ratios.items():
                key = {"first off": "first", "last off": "last", "both off": "both",
                       "first two off": "first2"}[name]
                values[arm][key + ".ratio"] = v
        out[s] = {"rows": rows, "pairs.all": len(pairs), "pairs.nocopy": len(kept),
                  "words": sum(map(len, rows)), "values": values}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("recount")
    ap.add_argument("research")
    ap.add_argument("out")
    args = ap.parse_args()
    R.below_normal()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    run = json.load(open(args.recount))
    pub = published()
    checks = []

    def check(kind, section, arm, key, pubval, mine, tol, ok, deciding, note="", where=""):
        checks.append({"check": kind, "section": section, "arm": arm, "value": key,
                       "published": pubval, "mine": mine, "tolerance": tol,
                       "result": "match" if ok else "FAIL",
                       "deciding": "yes" if deciding else "no", "note": note,
                       "file:line": where})

    for (s, arm, key), (text, line) in sorted(pub.items()):
        d = run["sections"][s]["drawn"][arm][key]
        p = float(text)
        half = 0.5 * 10 ** -digits(text)
        tol = 3 * d["se"]
        gap = max(0.0, abs(d["value"] - p) - half)
        note = f"z={(p - d['value']) / d['se']:+.2f}"
        if gap <= tol < abs(d["value"] - p):
            note += "; needs the rounding half-step"
        check("drawn", s, arm, key, text, f"{d['value']:.4f}", f"{tol:.4f}", gap <= tol,
              (arm, key) in DECIDING, note, f"results/t219.md:{line}")
        fixed = run["sections"][s]["fixed"][arm][key]
        check("fixed seeds", s, arm, key, text, f"{fixed:.4f}", "printed digits",
              f"{fixed:.{digits(text)}f}" == text.lstrip("+"), False,
              where=f"results/t219.md:{line}")

    for s in R.SECTIONS:
        for arm in R.ARMS:
            d = run["sections"][s]["drawn"][arm]["margin"]
            printed = float(pub[s, arm, "both.ratio"][0]) - float(pub[s, arm, "first.ratio"][0])
            check("margin >= 0.3", s, arm, "both - first", f"{printed:.2f}",
                  f"{d['value']:.4f}", "0.3", d["value"] >= 0.3, True,
                  f"se={d['se']:.4f}; under 0.3 in {d['under_0.3']}/{run['reps']} draws",
                  f"results/t219.md:{pub[s, arm, 'both.ratio'][1]}")

    ref = reviewed(args.research, Path(args.ivtff).parent.parent)
    mine = R.load(args.ivtff, R.READING)
    for s in R.SECTIONS:
        sec = mine[s]
        counts = R.counts(sec)
        for key in ("words", "pairs.all", "pairs.nocopy"):
            check("count", s, "", key, ref[s][key], counts[key], "exact",
                  ref[s][key] == counts[key], True, "published column is the reviewed code",
                  DATA)
        rows = collections.defaultdict(list)
        for (_, line), w in zip(sec.place, sec.words):
            rows[line].append(sec.types[w])
        a = [(n, rows[n]) for n in sorted(rows)]
        b = ref[s]["rows"]
        bad = [n for (n, x), y in zip(a, b) if x != y]
        check("line words", s, "", "glyph tuples", len(b), len(a), "exact",
              len(a) == len(b) and not bad, True, "published column is the reviewed code",
              " ".join(f"{DATA}:{n}" for n in bad) or DATA)
        for arm in R.ARMS:
            for key, v in ref[s]["values"][arm].items():
                fixed = run["sections"][s]["fixed"][arm][key]
                check("replay", s, arm, key, f"{v:.10f}", f"{fixed:.10f}", "1e-9",
                      abs(v - fixed) < 1e-9, False, "published column is the reviewed code",
                      "scripts/t219_core.py")

    # one convention at a time, with the reviewed seeds
    alternatives = [
        ("glyph unit", "unit", "char"), ("pages read", "pages", "all"),
        ("drawing gap <->", "gap", "join"), ("drawing gap <~>", "tilde", "split"),
        ("comma", "comma", "join"), ("word with other marks", "odd", "break"),
        ("word with other marks", "odd", "strip"), ("pair reach", "across", "paragraph"),
        ("empty cut-down word", "empty", "drop"), ("near copy", "near", "equal"),
        ("near copy", "near", "none"), ("pairs per estimate", "sample", "2000"),
        ("pairs per estimate", "sample", "all"), ("subsamples", "draws", "1"),
        ("shuffles", "shuffles", "20"), ("shuffle scope", "scope", "section"),
        ("shuffle scope", "scope", "page"), ("shuffle scope", "scope", "line"),
        ("ratio", "ratio", "mean"),
    ]
    steps = []
    for step, key, value in alternatives:
        opt = dict(R.READING, **{key: value})
        secs = R.load(args.ivtff, opt)
        got = {(s, arm): R.fixed_seeds(secs[s], arm) for s in R.SECTIONS for arm in R.ARMS}
        printed = outside = 0
        for (s, arm, name), (text, _) in pub.items():
            if (arm, name) not in DECIDING:
                continue
            v = got[s, arm][name]
            printed += f"{v:.{digits(text)}f}" == text.lstrip("+")
            half = 0.5 * 10 ** -digits(text)
            tol = 3 * run["sections"][s]["drawn"][arm][name]["se"]
            outside += abs(v - float(text)) - half > tol
        row = {"step": step, "adopted": R.READING[key], "alternative": value,
               "pairs_A": len(secs["A"].pairs["all"]), "pairs_B": len(secs["B"].pairs["all"]),
               "as_printed_of_14": printed, "outside_3se_of_14": outside}
        for s in R.SECTIONS:
            for arm in R.ARMS:
                for name in ("whole.excess", "first.ratio", "both.ratio", "margin"):
                    row[f"{s}.{arm}.{name}"] = f"{got[s, arm][name]:.3f}"
        steps.append(row)
        print(step, value, printed, outside, flush=True)

    # negative control: a wrong glyph unit must be caught
    wrong = R.load(args.ivtff, dict(R.READING, unit="char"))
    caught = sum(
        abs(R.fixed_seeds(wrong[s], "all")[k] - ref[s]["values"]["all"][k]) >= 1e-9
        for s in R.SECTIONS for k in ref[s]["values"]["all"])
    check("negative control", "A B", "all", "char unit differs from replay", ">0", caught,
          "", caught > 0, False)

    for name, rows in (("checks.csv", checks), ("unstated.csv", steps)):
        with open(out / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    failed = [c for c in checks if c["result"] == "FAIL"]
    print(f"checks {len(checks)}, failed {len(failed)}, "
          f"deciding failed {sum(c['deciding'] == 'yes' for c in failed)}")
    for c in failed:
        print(c)


if __name__ == "__main__":
    main()

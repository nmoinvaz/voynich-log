"""T1597: judge the recount against T123's printed values under the plan's tolerances, and list the
chants where the text barlines and the Volpiano barlines differ. Usage: t1597_compare.py CHANT_CSV OUT_DIR"""
import collections
import csv
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1597_recount as rc  # noqa: E402

REPORT, LEDGER = "results/t123_126.md", "findings.csv"
ROOT = Path(__file__).resolve().parent.parent


def targets():
    out = {}
    for n, line in enumerate((ROOT / REPORT).read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"\| (genre_[har]) \| ([\d,]+) \| ([\d,]+) \| (n/a|\d+%) \|", line)
        if m:
            out[m[1]] = {"case": f"{REPORT}:{n}", "chants": int(m[2].replace(",", "")),
                         "pairs": int(m[3].replace(",", "")),
                         "kept": None if m[4] == "n/a" else int(m[4][:-1])}
    return out


def ledger_line():
    for n, line in enumerate((ROOT / LEDGER).read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("F120,"):
            return f"{LEDGER}:{n}", line
    raise SystemExit("F120 not found")


def judge(res, target):
    """Rows of (genre, metric, target, own, tolerance, ok, note)."""
    rows = []
    for g in rc.GENRES:
        t, o = target[g], res[g]
        for metric in ("chants", "pairs"):
            rows.append((g, metric, t[metric], o[metric], "exact", t[metric] == o[metric], ""))
        if t["kept"] is None:
            rows.append((g, "kept", "n/a", "n/a" if o["kept"] is None else f"{o['kept']:.2f}", "exact",
                         o["kept"] is None, f"{o['pairs']} pairs, under the code's 200"))
        else:
            r = o["replicates"]
            tol = 4 * math.sqrt(r["sd"] ** 2 + r["sd"] ** 2 / rc.REPS) + 0.5
            rows.append((g, "kept", t["kept"], f"{r['mean']:.2f}", f"{tol:.2f}",
                         abs(r["mean"] - t["kept"]) <= tol,
                         f"target seeds {o['kept']:.2f}; 95% {r['p025']:.0f} to {r['p975']:.0f}"))
    return rows


def calls(res):
    hymn_na = res["genre_h"]["kept"] is None
    means = [res[g]["replicates"]["mean"] for g in ("genre_a", "genre_r")]
    return [("all", "call undecided (hymn arm n/a)", "yes", "yes" if hymn_na else "no", "exact", hymn_na, ""),
            ("all", "no reset: antiphon and responsory both at least 80", "yes",
             "yes" if min(means) >= 80 else "no", "exact", min(means) >= 80,
             f"means {means[0]:.1f} and {means[1]:.1f}")]


def barline_cases(path):
    csv.field_size_limit(10 ** 8)
    cases, tally = [], collections.Counter()
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        reader.fieldnames
        end = reader.line_num
        for r in reader:
            start, end = end + 1, reader.line_num
            g, text, vol = r["genre_id"], r["full_text_manuscript"], r["volpiano"]
            if g not in rc.GENRES or not text or not vol:
                continue
            words, barred = rc.text_words(text, "delete", "join")
            marks = rc.melody_marks(vol)
            if len(words) < 8 or len(words) != len(marks):
                continue
            in_text = [i for i in range(1, len(words)) if barred[i]]
            in_tune = [i for i in range(1, len(words)) if marks[i] == "bar"]
            for i in in_text:
                tally[g, "text", marks[i] or "none"] += 1
                tally[g, "text before euouae"] += words[i] == "euouae"
            tally[g, "tune"] += len(in_tune)
            tally[g, "both"] += len(set(in_text) & set(in_tune))
            if in_text != in_tune:
                cases.append((f"dl/cantus/csv/chant.csv:{start}", r["id"], g,
                              " ".join(map(str, in_text)), " ".join(map(str, in_tune))))
    return cases, tally


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rc.below_normal()
    out = Path(sys.argv[2])
    result = json.loads((out / "recount.json").read_text(encoding="utf-8"))
    target = targets()
    ledger, text = ledger_line()
    for needle in ("85 chants", "7 pairs", "6,965", "5,547", "234%", "2,275", "1,850", "180%"):
        assert needle in text.replace('""', '"') or needle.replace(" ", "") in text, needle
    checks = []
    for reading, judged in (("stated", "yes"), ("code", "no")):
        for g, metric, t, o, tol, ok, note in judge(result[reading], target) + calls(result[reading]):
            case = target[g]["case"] if g in target else ledger
            checks.append((reading, judged, case, g, metric, t, o, tol, "match" if ok else "FAIL", note))
    wrong = {g: dict(v) for g, v in target.items()}
    wrong["genre_a"]["pairs"] += 1
    wrong["genre_a"]["kept"] += 250
    caught = [r for r in judge(result["code"], wrong) if r[0] == "genre_a" and not r[5]]
    checks.append(("control", "no", target["genre_a"]["case"], "genre_a", "planted wrong pairs and kept",
                   "2 failures", f"{len(caught)} failures", "exact", "match" if len(caught) == 2 else "FAIL", ""))
    write_csv(out / "checks.csv", ("reading", "judged", "case", "genre", "metric", "target", "own",
                                   "tolerance", "verdict", "note"), checks)
    cases, tally = barline_cases(sys.argv[1])
    write_csv(out / "barline_cases.csv", ("case", "chant_id", "genre", "text_bar_before_word",
                                          "volpiano_bar_before_word"), cases)
    summary = {g: {" ".join(k[1:]): v for k, v in sorted(tally.items()) if k[0] == g} for g in rc.GENRES}
    for g in rc.GENRES:
        summary[g]["chants_differing"] = sum(c[2] == g for c in cases)
    (out / "barlines.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n",
                                       encoding="utf-8", newline="\n")
    for row in checks:
        print(" | ".join(map(str, row)))
    print(json.dumps(summary))
    for g in rc.GENRES:
        only_text = next((c for c in cases if c[2] == g and set(c[3].split()) - set(c[4].split())), None)
        only_tune = next((c for c in cases if c[2] == g and set(c[4].split()) - set(c[3].split())), None)
        print(g, "text only:", only_text, "tune only:", only_tune)


main()

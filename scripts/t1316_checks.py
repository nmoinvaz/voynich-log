import csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1316_recount as rc  # noqa: E402

OUT = rc.ROOT / "results/t1316"
REPORT = "results/t407/t407.md"
ROUND = 0.0005
EFFECTS = [
    ("letters_only", "Words holding ?, @nnn; or an apostrophe", "keep the slot, never match",
     "dropped before positions and line edges are set (scripts/t328_gap_junction.py, lines)"),
    ("glyph_units", "Unit of one edit", "one transcription character",
     "cth ckh cph cfh ch sh count as one unit (scripts/song_check.py, TOK)"),
    ("at_opens", "What opens a paragraph", "<%> only", "<%> or an @ locator"),
    ("tilde_joins", "<~> inside a line", "separates words", "removed, so the words join"),
    ("run_on", "Lines outside <%>...<$>", "left out, paragraph ends at a page change",
     "kept, paragraph runs on to the next <$> or opening"),
    ("no_rosettes", "Rosettes foldout (fRos, $L=B)", "included", "left out by the page-name pattern"),
    ("rank_bounds", "Percentile of 500 bootstraps", "interpolated", "sorted values 12 and 486"),
]
SHARED = [
    ("Reading distance", "index over all words of the paragraph, edge words included"),
    ("Across one break", "adjacent lines of one paragraph"),
    ("Paragraphs counted", "at least two lines"),
    ("Shuffle groups", "inner words by word index from the line start"),
    ("Bootstrap", "500 resamples of paragraphs, not in the report"),
    ("Pooling and log", "counts summed over paragraphs and distances, natural log"),
    ("Alternate readings and commas", "first reading, comma splits words"),
    ("Locus types", "every P type"),
]


def report_rows():
    out = {}
    for n, line in enumerate((rc.ROOT / REPORT).read_text().splitlines(), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0].startswith("Voynich"):
            lo, hi = cells[5].split(" to ")
            tag, group = cells[0].split()[1:]
            out[f"{tag} {group}"] = (n, dict(paragraphs=int(cells[1]), same=float(cells[2]),
                                             across=float(cells[3]), D=float(cells[4]),
                                             lo=float(lo), hi=float(hi)))
    return out


def check(where, row, name, theirs, res, deciding=True):
    mine = res[name]
    if name == "paragraphs":
        tol, ok, strict, shown = 0, mine == theirs, mine == theirs, mine
    else:
        se = res["se_" + name]
        diff = abs(mine - theirs)
        tol, ok, strict, shown = round(3 * se + ROUND, 5), diff <= 3 * se + ROUND, diff <= 3 * se, f"{mine:.5f}"
    return dict(name=f"{row} {name}", where=where, T407=theirs, recount=shown, tolerance=tol,
                deciding="yes" if deciding else "no", **{"pass": "yes" if ok else "no"},
                pass_without_rounding="yes" if strict else "no")


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    reviewed = dict.fromkeys(rc.NAMES, True)
    res = rc.run(reviewed)
    theirs = report_rows()
    rows = [check(f"{REPORT}:{line}", key, name, value, res[key])
            for key, (line, vals) in theirs.items() for name, value in vals.items()]

    with (rc.ROOT / "findings.csv").open(newline="") as f:
        for line, rec in enumerate(f, 1):
            if rec.startswith("F431,"):
                break
    where = f"findings.csv:{line}"
    for key, vals in (("ZL A+B", dict(same=1.158, across=1.131, D=0.024, lo=-0.025, hi=0.070)),
                      ("IT A+B", dict(D=0.019, lo=-0.033, hi=0.075))):
        rows += [check(where, f"F431 {key}", n, v, res[key]) for n, v in vals.items()]

    both = [res["ZL A+B"], res["IT A+B"]]
    verdict = ("units" if all(r["D"] >= 0.10 and r["lo"] > 0 for r in both) else
               "not units" if all(r["lo"] <= 0 <= r["hi"] for r in both) else "undecided")
    ok = "yes" if verdict == "not units" else "no"
    rows.append(dict(name="task rule verdict", where=f"{REPORT}:16", T407="not units", recount=verdict,
                     tolerance=0, deciding="yes", **{"pass": ok}, pass_without_rounding=ok))
    write(OUT / "checks.csv", rows)
    (OUT / "reviewed.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")

    unstated = []
    for flag, step, first, code in EFFECTS:
        other = rc.run(dict(reviewed, **{flag: False}))
        changed = []
        for key in other:
            a, b = other[key], res[key]
            d = [f"{n} {a[n]}->{b[n]}" for n in ("paragraphs", "pairs_same", "pairs_across", "obs_same", "obs_across")
                 if a[n] != b[n]]
            d += [f"{n} {a[n]:.3f}->{b[n]:.3f}" for n in ("same", "across", "D", "lo", "hi")
                  if f"{a[n]:.3f}" != f"{b[n]:.3f}"]
            if d and key.endswith("A+B"):
                changed.append(f"{key}: " + ", ".join(d))
        unstated.append(dict(step=step, first_pass=first, reviewed_code=code,
                             effect_first_to_reviewed="; ".join(changed) or "none on the A+B rows"))
    unstated += [dict(step=s, first_pass=v, reviewed_code="same", effect_first_to_reviewed="none")
                 for s, v in SHARED]
    write(OUT / "unstated.csv", unstated)
    failed = [r for r in rows if r["pass"] == "no"]
    print(f"{len(rows)} checks, {len(failed)} failing, rule verdict: {verdict}")
    for r in failed:
        print("FAIL", r["where"], r["name"], r["T407"], r["recount"], r["tolerance"])


if __name__ == "__main__":
    main()

"""Judge the recount against T145's table. py t1604_compare.py ZL OUT"""
import csv
import json
import os
import re
import sys
from math import sqrt

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import t1604_judged as judged  # noqa: E402

REPORT = "results/t093_094_145_146_148.md"
DRAWS = 200
TEXTS = (("chant", "| Cantus staff lines", ("D1", "D4", "D7", "D10", "D13")),
         ("A", "| Voynich A lines", ("D2", "D5", "D8", "D11", "D14")),
         ("B", "| Voynich B lines", ("D3", "D6", "D9", "D12", "D15")))
TUPLE = (1.0218554023342048, 0.9601990049751243, 2853)


def targets(root):
    out = {}
    with open(os.path.join(root, REPORT), encoding="utf-8") as f:
        for number, line in enumerate(f, 1):
            for text, start, _ in TEXTS:
                if line.startswith(start):
                    cell = [c.strip() for c in line.split("|")[2:-1]]
                    out[text] = {"units": int(cell[0].replace(",", "")),
                                 "real": float(cell[1].rstrip("%")),
                                 "shuffled": float(cell[2].rstrip("%")),
                                 "ratio": float(cell[3]), "p": float(cell[4]),
                                 "where": f"{REPORT}:{number}"}
    return out


def binomial_se(target, own):
    floor = 1 / (DRAWS + 1)
    values = (target, own)
    if any(v <= floor + 0.0005 or v >= 0.9995 for v in values):
        hits = sum(max(0, round(v * (DRAWS + 1)) - 1) for v in values)
        pooled = (hits + 1) / (2 * DRAWS + 2)
        se = sqrt(pooled * (1 - pooled) / DRAWS)
        return se, se
    return tuple(sqrt(v * (1 - v) / DRAWS) for v in values)


def judge(target, own):
    """quantity -> (target, own value, tolerance, matches)"""
    share_se = 100 * own["sd"] / sqrt(DRAWS)
    shuffled = 100 * own["shuffled"]
    real = 100 * own["real"]
    out = {"units": (target["units"], own["units"], 0, own["units"] == target["units"]),
           "real": (target["real"], round(real, 4), 0.05, f"{real:.1f}" == f"{target['real']:.1f}")}
    se = binomial_se(target["p"], own["p"])
    for name, value, tolerance in (
            ("shuffled", shuffled, 4 * sqrt(2) * share_se + 0.05),
            ("ratio", own["ratio"],
             4 * sqrt((target["ratio"] * share_se / shuffled) ** 2
                      + (own["ratio"] * share_se / shuffled) ** 2) + 0.005),
            ("p", own["p"], 4 * sqrt(se[0] ** 2 + se[1] ** 2) + 0.0005)):
        out[name] = (target[name], round(value, 4), round(tolerance, 4),
                     abs(value - target[name]) <= tolerance)
    return out


def gates(result):
    chant, a, b = (result[t]["own"] for t in ("chant", "A", "B"))
    return {"G1": chant["ratio"] >= 0.9,
            "G2": all(x["ratio"] <= 0.7 and x["p"] < 0.01 for x in (a, b))}


def brace_cases(zl):
    kept, deleted = {}, {}
    judged.voynich_units(zl, braces="keep", trace=kept)
    judged.voynich_units(zl, braces="delete", trace=deleted)
    return [(n, kept.get(n, (None, "-"))[1], deleted.get(n, (None, "-"))[1],
             (kept.get(n) or deleted.get(n))[0])
            for n in sorted(set(kept) | set(deleted))
            if kept.get(n) != deleted.get(n) and (kept.get(n) or deleted.get(n))[0] in ("A", "B")]


def main(zl, out):
    root = os.path.dirname(here)
    with open(os.path.join(out, "judged.json"), encoding="utf-8") as f:
        data = json.load(f)
    target = targets(root)
    with open(os.path.join(out, "merged_breaks.csv"), encoding="utf-8", newline="") as f:
        merged = list(csv.DictReader(f))
    braces = brace_cases(zl)

    rows = []
    summary = {"readings": {}}
    for reading, result in data["judged"].items():
        failed = []
        for text, _, checks in TEXTS:
            verdicts = judge(target[text], result[text]["own"])
            for check, (quantity, v) in zip(checks, verdicts.items()):
                rows.append((check, reading, text, quantity, v[0], v[1], v[2], int(v[3]),
                             target[text]["where"]))
                if v[3]:
                    continue
                failed.append(check)
                if reading == "stated_breaks" and text == "chant":
                    rows += [(check, reading, text, "case: lines code/split",
                              m["lines_code"], m["lines_split_at_every_7"], "", 0, m["file_line"])
                             for m in merged if m["changes_membership"] == "1"]
                if reading == "braces_deleted":
                    rows += [(check, reading, text, "case: first glyph kept/deleted", kept, gone, "",
                              0, f"dl/ivtff/ZL3b-n.txt:{n}")
                             for n, kept, gone, lang in braces if lang == text]
        passed = gates(result)
        for gate, ok in passed.items():
            rows.append((gate, reading, "chant" if gate == "G1" else "A B", "gate", 1, int(ok), 0,
                         int(ok), REPORT))
        summary["readings"][reading] = {"failed": failed, "gates": passed}

    control = {}
    for text, _, _ in TEXTS:
        base = target[text]
        own = data["judged"]["committed"][text]["own"]
        for quantity, shift in (("units", 1), ("real", 0.2), ("shuffled", 1.0), ("ratio", 0.2),
                                ("p", -0.3 if base["p"] > 0.5 else 0.3)):
            wrong = dict(base, **{quantity: base[quantity] + shift})
            control[f"{text}_{quantity}"] = not judge(wrong, own)[quantity][3]
    summary["negative_control_all_fail"] = all(control.values())
    summary["negative_controls"] = len(control)

    replay = data["judged"]["committed"]["chant"]["replay"]
    summary["replay_tuple_equal"] = [replay["ratio"] == TUPLE[0],
                                     abs(replay["p"] - TUPLE[1]) < 1e-15,
                                     replay["units"] == TUPLE[2]]
    summary["replay_failed"] = [
        f"{text}_{q}" for text, _, _ in TEXTS
        for q, v in judge(target[text], data["judged"]["committed"][text]["replay"]).items()
        if not v[3]]
    a, b = (data["judged"]["braces_deleted"][t]["own"] for t in "AB")
    summary["braces_deleted_same_start_pairs"] = [a["real_pairs"], b["real_pairs"]]

    with open(os.path.join(out, "checks.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "reading", "text", "quantity", "target", "own", "tolerance", "match",
                    "file_line"])
        w.writerows(rows)
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")

    steps = [
        ("chant sample", "20,000 rows with volpiano, random.Random(3).sample",
         "scripts/t093_094_145_146_148.py:114",
         ["chant_all_chants", "chant_sample_seed_0", "chant_sample_seed_1", "chant_sample_seed_2",
          "chant_sample_seed_4"]),
        ("row order before sampling", "sorted by source_id, folio, sequence", "scripts/mx.py:59",
         ["chant_rows_in_csv_order"]),
        ("minimum lines", "a chant or page needs 4 lines",
         "scripts/t093_094_145_146_148.py:118;122", ["chant_min_2_lines", "voynich_min_2_lines"]),
        ("volpiano note set", "i w x y z 0 1 2 8 dropped, capitals lowercased", "scripts/mx.py:69",
         ["chant_keep_note_8"]),
        ("loci", "P loci only", "scripts/vx.py:33", ["voynich_all_loci"]),
        ("pages", "f<n>r/v pages, so no fRos", "scripts/vx.py:30", ["voynich_with_fRos"]),
        ("first glyph", "cth ckh cph cfh ch sh are one glyph", "scripts/song_check.py:22",
         ["voynich_single_letters"]),
        ("words", "only all a-z words; the line starts at the first one", "scripts/vx.py:38",
         ["voynich_first_letter_any_word"]),
    ]
    with open(os.path.join(out, "unstated.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "code", "alternative", "text", "units",
                    "real_pct", "shuffled_pct", "ratio", "p"])

        def put(step, convention, code, alternative, text, r):
            w.writerow([step, convention, code, alternative, text, r["units"],
                        f"{100 * r['real']:.2f}", f"{100 * r['shuffled']:.2f}",
                        f"{r['ratio']:.3f}", f"{r['p']:.3f}"])

        for step, convention, code, names in steps:
            for name in names:
                for text, r in data["toggles"][name].items():
                    put(step, convention, code, name, text, r)
        for text in "AB":
            put("braces", "letters inside {} kept", "scripts/vx.py:37", "braces_deleted", text,
                data["judged"]["braces_deleted"][text]["own"])
    print(json.dumps(summary, indent=1))
    print(len(rows), "rows;", len(braces), "lines differ by brace rule")


if __name__ == "__main__":
    main(*sys.argv[1:3])

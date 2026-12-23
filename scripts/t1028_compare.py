"""T1028: compare the recount with T875's published figures, convention by convention."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1028_recount as rc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED = {
    "ZL": {"paragraphs": 400, "pages": 68, "heads": {"p": 250, "t": 103, "k": 32, "f": 15},
           "ratio": "1.02"},
    "IT": {"paragraphs": 405, "pages": 69, "ratio": "1.01"},
}
# step, how the reviewed code reads it, the alternative
STEPS = (
    ("comma", "split", "join"),
    ("apostrophe", "drop", "keep"),
    ("bracket", "first", "unreadable"),
    ("brace", "letters", "unreadable"),
    ("entity", "unit", "drop"),
    ("entity", "unit", "unreadable"),
    ("compound", "chsh", "letters"),
    ("head_bench", "benched", "plain"),
    ("first_para", "page", "eligible"),
    ("first_para", "page", "none"),
    ("page_mean", "eligible", "all_b"),
    ("sd", "weighted", "plain"),
    ("locus", "P", "P0P1Pb"),
    ("empty_word", "placeholder", "skip"),
)
SEEDS = 20


def checks(label, name, got, published):
    """(check, expected, got, passed) for one reading."""
    want = EXPECTED[label]
    heads = want.get("heads") or published["gate"]["heads"]
    head = published["score"]["head"]
    out = [("paragraphs", want["paragraphs"], got["paragraphs"]),
           ("pages", want["pages"], got["pages"])]
    out += [(f"heads_{h}", heads[h], got["heads"][h]) for h in rc.HEADS]
    out += [("features", 33, got["features"]),
            ("open_paragraphs_dropped", 0, len(got["dropped"])),
            ("ratio_2dp", want["ratio"], f"{got['ratio']:.2f}")]
    out = [(check, e, g, e == g) for check, e, g in out]
    out.append(("T_against_score_json", f"{head['T']:.6f}", f"{got['T']:.6f}",
                abs(got["T"] - head["T"]) <= 1e-9 * head["T"]))
    return out


def keys(rows):
    return {(p["page"], p["line"]): (p["head"], len(p["body"])) for p in rows}


def first_difference(name, base, other):
    a, b = keys(base), keys(other)
    moved = sorted((line, page) for page, line in set(a) | set(b)
                   if a.get((page, line)) != b.get((page, line)))
    return (f"{name}:{moved[0][0]}", len(moved)) if moved else ("", 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    rc.lower_priority()
    os.makedirs(args.out, exist_ok=True)
    with open(f"{ROOT}/results/t875/score.json") as handle:
        score = json.load(handle)
    with open(f"{ROOT}/results/t875/gate.json") as handle:
        gate = json.load(handle)

    def table(name, header):
        handle = open(os.path.join(args.out, name), "w", newline="\n")
        handle.write(header + "\n")
        return handle

    failed = 0
    with table("checks.csv", "check,reading,expected,got,verdict,where") as out, \
            table("unstated.csv", "step,reviewed,alternative,reading,paragraphs,pages,p,t,k,f,"
                  "features,T,ratio,ratio_2dp,paragraphs_changed,first_change") as steps, \
            table("seeds.csv", "reading,seed,ratio,p") as seeds:
        for label, name in rc.READINGS:
            path = f"{rc.DATA}/{name}"
            published = {"score": score[label], "gate": gate[label]}
            base = rc.run(path, rc.DEFAULTS, f"1028:{label}", 9999)
            for check, expected, got, passed in checks(label, name, base, published):
                failed += not passed
                out.write(f"{check},{label},{expected},{got},{'pass' if passed else 'FAIL'},"
                          f"{'' if passed else name}\n")
            with open(path, "rb") as handle:
                digest = rc.hashlib.sha256(handle.read()).hexdigest()
            same = digest == score["inputs"][label]
            failed += not same
            out.write(f"input_sha256,{label},{score['inputs'][label][:12]},{digest[:12]},"
                      f"{'pass' if same else 'FAIL'},{'' if same else name}\n")

            # negative control: a reading known to be wrong must fail the checks
            wrong = rc.run(path, dict(rc.DEFAULTS, head_bench="plain"), f"1028:{label}", 999)
            caught = [c for c, _, _, ok in checks(label, name, wrong, published) if not ok]
            where, _ = first_difference(name, base["rows"], wrong["rows"])
            caught_ok = "paragraphs" in caught and bool(where)
            failed += not caught_ok
            out.write(f"negative_control_plain_heads,{label},fails,{len(caught)} checks fail,"
                      f"{'pass' if caught_ok else 'FAIL'},{where}\n")
            out.flush()

            for step, reviewed, alternative in STEPS:
                got = rc.run(path, dict(rc.DEFAULTS, **{step: alternative}), f"1028:{label}", 9999)
                where, moved = first_difference(name, base["rows"], got["rows"])
                heads = ",".join(str(got["heads"][h]) for h in "ptkf")
                steps.write(f"{step},{reviewed},{alternative},{label},{got['paragraphs']},"
                            f"{got['pages']},{heads},{got['features']},{got['T']:.3f},"
                            f"{got['ratio']:.4f},{got['ratio']:.2f},{moved},{where}\n")
                steps.flush()
                print(label, step, alternative, f"{got['ratio']:.4f}", flush=True)

            total_mean, rounds = base["mean"], 0
            for i in range(1, SEEDS + 1):
                got = rc.run(path, rc.DEFAULTS, f"1028:{label}:{i}", 9999)
                seeds.write(f"{label},1028:{label}:{i},{got['ratio']:.6f},"
                            f"{(1 + got['above']) / 10000:.4f}\n")
                seeds.flush()
                total_mean += got["mean"]
                rounds += f"{got['ratio']:.2f}" == EXPECTED[label]["ratio"]
            pooled = base["T"] / (total_mean / (SEEDS + 1))
            seeds.write(f"{label},pooled_{(SEEDS + 1) * 9999}_draws,{pooled:.6f},\n")
            seeds.write(f"{label},seeds_rounding_to_{EXPECTED[label]['ratio']},{rounds}/{SEEDS},\n")
            print(label, "pooled", f"{pooled:.6f}", "rounds", rounds, flush=True)
    print("failed checks", failed)
    return 0


if __name__ == "__main__":
    sys.exit(main())

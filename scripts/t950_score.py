"""Census of letter agreement, interior cuts and unresolved unreadable marks."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t950_gate import compare, gate, plain, require, save, stream, verdict

KINDS = ("same", "cuts", "letters", "one", "optional", "unresolved",
         "empty", "other", "missing_it", "missing_vt")


def describe(row):
    if row is None:
        return ("missing", "", "", "")
    text, _ = stream(row)
    status = "empty" if not text else "plain" if plain(text) else "nonplain"
    return (status, len(row["toks"]), len(text), text.count("?"))


def offsets(xs):
    return " ".join(map(str, xs))


def score(dl, verify):
    it, vt = gate(dl)
    rows, exceptions = [], []
    counts = Counter()
    lengths = Counter()
    for page, number in sorted(it.keys() | vt.keys()):
        key = (page, number)
        left, right = it.get(key), vt.get(key)
        kind, u, v = compare(left, right)
        a, b = describe(left), describe(right)
        group = "unmatched" if "missing" in (a[0], b[0]) else "equal" if a[1] == b[1] else "unequal"
        counts[kind, group] += 1
        fields = (page, number, kind, group, *a, *b, offsets(u), offsets(v))
        rows.append(fields)
        if kind != "same":
            exceptions.append(fields)

        # Recheck each eligible line directly from unit lists and token boundaries.
        if left and right:
            words = [["".join(t) for t in side["toks"]] for side in (left, right)]
            raw = ["".join(seq) for seq in words]
            eligible = all(s.isascii() and s.isalpha() for s in raw)
            require(eligible == (kind in KINDS[:3]), ("eligibility", key))
            if eligible:
                joined = raw[0].lower() == raw[1].lower()
                require(joined == (kind != "letters"), ("letters", key))
                if joined:
                    require((" ".join(words[0]).lower() == " ".join(words[1]).lower())
                            == (kind == "same"), ("cuts", key))
            if kind in ("one", "optional", "unresolved"):
                lengths[kind, a[3], a[2] - b[2], group] += 1
                pattern = raw[0].lower().replace("?", ".?")
                matches = bool(re.fullmatch(pattern, raw[1].lower()))
                require(matches == (kind != "unresolved"), ("anchors", key))
                require((matches and a[2] == b[2]) == (kind == "one"), ("one letter", key))

    summary = []
    for kind in KINDS:
        by_count = [counts[kind, g] for g in ("equal", "unequal", "unmatched")]
        summary.append((kind, *by_count, sum(by_count)))
    require(sum(row[-1] for row in summary) == len(rows), "partition")
    n = sum(row[-1] for row in summary[:3])
    changed = summary[2][-1]
    shared = len(it.keys() & vt.keys())
    decision = verdict(n, changed, shared)
    header = ("page number kind token_counts it_status it_words it_chars it_marks "
              "vt_status vt_words vt_chars vt_marks it_only_cuts vt_only_cuts")
    save("census", header, rows, verify)
    save("exceptions", header, exceptions, verify)
    save("summary", "kind equal_counts unequal_counts unmatched total", summary, verify)
    save("lengths", "kind it_marks it_minus_vt_chars token_counts lines",
         [(*key, lengths[key]) for key in sorted(lengths)], verify)
    save("call", "shared plain coverage letter_differences verdict",
         [(shared, n, f"{n / shared:.8f}", changed, decision)], verify)
    print(decision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    score(args.dl, args.verify)

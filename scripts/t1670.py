"""T1670: does Latin verse drift along the line by its own null? Method: results/t1670/plan.md.

Usage: t1670.py check | forecast DL  [--out DIR]
"""
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1646  # noqa: E402

t1637, t1633, t1619, t1600 = t1646.t1637, t1646.t1633, t1646.t1619, t1646.t1600
SEED, REACH = 1670, 0.97
t1646.SEED = t1633.SEED = t1600.SEED = SEED
t1646.REACH = REACH
NAME, WORDS = "regimen", range(4, 15)
TYPE_FLOOR, LOWER = t1600.MIN_TOKENS, (20, 10, 5)


def kept(lines):
    return [line for line in lines if len(line[2]) in WORDS]


def one_letter_pairs(types):
    return [(a, b) for a, b in itertools.combinations(sorted(types), 2)
            if len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1]


def at_floor(counts, floor):
    """Classes and twins when a twin needs this many mid-line tokens, with and without the 5-pair floor."""
    t1600.MIN_TOKENS = floor
    found = t1619.classes(counts)
    t1600.MIN_TOKENS = TYPE_FLOOR
    out = {}
    for field, lists in (("eligible", t1619.eligible(found)), ("all", found)):
        out[field] = {"classes": len(lists), "pairs": sum(map(len, lists.values())),
                      "twin_tokens": sum(counts[w] for w in t1637.tracked_of(lists))}
    return out


def counted(lines):
    counts = t1600.mid_counts(lines)
    sizes = [len(words) for _, _, words in lines]
    frequent = {w: n for w, n in counts.items() if n >= TYPE_FLOOR}
    return {"lines": len(lines), "tokens": sum(sizes), "mid_tokens": sum(counts.values()),
            "types": len(counts), "words_per_line": {str(n): sizes.count(n) for n in sorted(set(sizes))},
            "frequent_types": frequent, "frequent_one_letter_pairs": one_letter_pairs(frequent),
            "floors": {str(f): at_floor(counts, f) for f in (TYPE_FLOOR, *LOWER)}}


def counts_md(data):
    md = ["# T1670 counts", "",
          "Type counts and line lengths. No position is scored.", "",
          f"{data['lines']:,} lines, {data['tokens']:,} tokens, {data['mid_tokens']:,} mid-line tokens, "
          f"{data['types']:,} mid-line types.", "",
          "| Words in line | " + " | ".join(data["words_per_line"]) + " |",
          "|---|" + "---:|" * len(data["words_per_line"]),
          "| Lines | " + " | ".join(map(str, data["words_per_line"].values())) + " |", "",
          f"Types with {TYPE_FLOOR} or more mid-line tokens: "
          + ", ".join(f"`{w}` {n}" for w, n in sorted(data["frequent_types"].items(), key=lambda kv: (-kv[1], kv[0])))
          + f". Pairs of them differing in one letter: {len(data['frequent_one_letter_pairs'])}.", "",
          "| Type floor | Classes with 5+ pairs | Twin tokens | All classes | Twin pairs | Twin tokens |",
          "|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {f} | {r['eligible']['classes']} | {r['eligible']['twin_tokens']:,} | {r['all']['classes']} | "
           f"{r['all']['pairs']} | {r['all']['twin_tokens']:,} |" for f, r in data["floors"].items()]
    return md + ["", f"The rule's floor is {TYPE_FLOOR}. The others decide nothing."]


def run_forecast(dl, out):
    lines, committed = t1637.checked(dl, t1646.SOURCE, NAME)
    lines = kept(lines)
    lists = t1637.lists_of(lines)
    if lists != committed:
        raise ValueError("the 4 to 14 word bound changed T1637's class list")
    data = counted(lines)
    t1600.dump(out, "counts.json", data)
    t1646.write(out, "counts.md", counts_md(data))

    found = t1646.forecast_text(NAME, lines, lists)
    found["verdict"] = None if found["reachable"] else "control-failed"
    t1600.dump(out, "forecast.json", found)
    md = ["# T1670 forecast", "",
          f"A forecast copy's D is {t1646.PLANT:+.3f} plus the class's D in one of 10,000 within-line shuffles "
          f"(seed {SEED}). q is the share of 10,000 forecast copies with p below .01. No observed Q is computed.", "",
          "| Classes | Lines | Twin tokens | Null mean Q | Null max Q | Forecast mean Q | q | Bar |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|",
          f"| {len(found['classes'])} | {found['lines']} | {found['twin_tokens']} | {found['null']['mean']:.2f} | "
          f"{found['null']['max']:.2f} | {found['mean_Q']:.2f} | {found['q']:.4f} | {REACH:.2f} |", "",
          "**Gate: passes.**" if found["reachable"] else "**Gate: control-failed.**"]
    t1646.write(out, "forecast.md", md)
    print(f"{NAME}: {len(lists)} classes, q {found['q']:.4f}, gate {'passes' if found['reachable'] else 'fails'}")


def check():
    assert [len(w) for _, _, w in kept([("", "", ["a"] * n) for n in (3, 4, 14, 15)])] == [4, 14]
    assert one_letter_pairs({"et", "ut", "est", "in"}) == [("et", "ut")]
    counts = {"et": 30, "ut": 12, "in": 40}
    assert at_floor(counts, 30)["all"] == {"classes": 0, "pairs": 0, "twin_tokens": 0}
    assert at_floor(counts, 10)["all"] == {"classes": 1, "pairs": 1, "twin_tokens": 42}
    assert at_floor(counts, 10)["eligible"]["classes"] == 0 and t1600.MIN_TOKENS == TYPE_FLOOR == 30
    assert t1646.SEED == t1633.SEED == t1600.SEED == SEED and t1646.REACH == 0.97
    empty = t1646.forecast_text("toy", [("", "", ["x", "a", "b", "x"])] * 5, {})
    assert empty["classes"] == [] and empty["mean_Q"] == 0 and empty["q"] == 0 and not empty["reachable"]
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1670"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    if phase != "forecast":
        raise SystemExit(__doc__)
    out.mkdir(parents=True, exist_ok=True)
    run_forecast(dl, out)


if __name__ == "__main__":
    main()

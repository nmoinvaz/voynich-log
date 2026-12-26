"""T1841: decipherer problems whose written words may be two words joined or half of a split word.
Plan: results/t1841/plan.md.

Usage (from the repo root):
  t1841_space.py rebuild SRC OUT [NAME...]   rebuild window problems from SRC (each NAME.txt and NAME.lines.json) into
                                             OUT, with the new splits and their priors; schedule and seed kept
  t1841_space.py priors PROBLEM              the priors a rebuild of PROBLEM would use
Nothing printed holds cipher or manuscript text."""
import csv, json, math, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = HERE.parent / "results/t1802/counts.csv"
ROLE = {"W": 0, "P": 1, "S": 2}


def rates(path=COUNTS):
    """Space moves per Currier B word, the rates T1806's noisy copies use: spaces taken out, spaces put in a word."""
    with open(path, newline="") as f:
        row = next(r for r in csv.DictReader(f) if (r["section"], r["language"]) == ("all", "B"))
    words = int(row["words"])
    return dict(p_space=(int(row["space_some"]) + int(row["space_doubtful"])) / words,
                p_inner=(int(row["inner_some"]) + int(row["inner_doubtful"])) / words)


def priors(words, q, r=None):
    """Per written word: join, the chance it is two words run together; half, that it is the prefix (or the suffix)
    of a two-unit word split at its unit boundary; one, that it is a whole word."""
    r = r or rates()
    per = 1 - r["p_space"] + r["p_inner"]  # written words per true word
    long = [len(w) for w in words if len(w) > 1]
    edge = sum(1 / (n - 1) for n in long) / len(long)  # a split falls on the unit boundary
    join = r["p_space"] / per
    half = r["p_inner"] * q * edge / per
    return dict(join=join, half=half, one=1 - join - 2 * half, q=q, **r)


def one_word(g):
    """t618_solve.options, each unit as (role, glyphs, glyph count): one whole unit, or a prefix and a suffix."""
    return [(("W", "".join(g), len(g)),)] + [(("P", "".join(g[:k]), k), ("S", "".join(g[k:]), len(g) - k))
                                            for k in range(1, len(g))]


def splits(g, standalone, pr):
    """Every split of the glyph word g with its log prior. Two words only where both occur as written words."""
    whole = "".join(g)
    kind = lambda o: math.log(pr["q"] if len(o) == 2 else 1 - pr["q"])
    out = [(o, math.log(pr["one"]) + kind(o)) for o in one_word(g)]
    out += [((("P", whole, len(g)),), math.log(pr["half"])), ((("S", whole, len(g)),), math.log(pr["half"]))]
    for c in range(1, len(g)):
        left, right = g[:c], g[c:]
        if "".join(left) in standalone and "".join(right) in standalone:
            for lo in one_word(left):
                for ro in one_word(right):
                    out.append((lo + ro, math.log(pr["join"]) - math.log(len(g) - 1) + kind(lo) + kind(ro)))
    return out


def problem(words, pr):
    """Types, units and per-split priors over words (each a list of glyphs), in the layout of t1801_run.problem."""
    standalone = {"".join(w) for w in words}
    ids, length, types, lps, tid = {}, {}, [], [], {}
    for w in words:
        key = tuple(w)
        if key in tid:
            continue
        tid[key] = len(types)
        opts = splits(list(w), standalone, pr)
        for o, _ in opts:
            for role, s, n in o:
                ids.setdefault((role, s), len(ids))
                assert length.setdefault((role, s), n) == n, "a unit with two glyph counts"
        types.append([[ids[(role, s)] for role, s, _ in o] for o, _ in opts])
        lps.append([lp for _, lp in opts])
    units = [(ROLE[r], length[(r, s)]) for r, s in ids]
    return dict(units=units, types=types, words=[tid[tuple(w)] for w in words], lps=lps)


def text(head, prob, tail):
    """A gibbs_t1841 problem: the A, T and P sections of head, the new U, Y, W and Z sections, then tail's S."""
    out = head + ["U", str(len(prob["units"]))] + [f"{r} {n}" for r, n in prob["units"]]
    out += ["Y", str(len(prob["types"]))]
    out += [f"{len(c)} " + " ".join(f"{len(s)} " + " ".join(map(str, s)) for s in c) for c in prob["types"]]
    out += ["W", str(len(prob["words"])), " ".join(map(str, prob["words"]))]
    classes = sorted({lp for row in prob["lps"] for lp in row})
    index = {lp: i for i, lp in enumerate(classes)}
    out += ["Z", str(len(classes)), " ".join(map(repr, classes)), " ".join(str(index[lp]) for row in prob["lps"] for lp in row)]
    return "\n".join(out) + "\nS\n" + tail


def read_head(body):
    """The A, T and P sections of a t1801_run.text problem, its q, its word count and its S section."""
    head, tail = body.split("\nS\n")
    rows = head.split("\n")
    assert rows[0] == "A" and rows[2] == "T" and rows[4] == "P" and rows[9] == "U", "not a t1801_run.text problem"
    words = int(rows[rows.index("W") + 1])
    return rows[:9], float(rows[8]), words, tail


def rebuild(src, out, name, pr_rates=None):
    body = (src / f"{name}.txt").read_text(encoding="utf-8")
    head, q, nwords, tail = read_head(body)
    lines = json.loads((src / f"{name}.lines.json").read_text())
    words = [w for ln in lines for w in ln]
    assert len(words) == nwords, f"{name}: lines and problem differ in words"
    pr = priors(words, q, pr_rates)
    prob = problem(words, pr)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.txt").write_text(text(head, prob, tail), encoding="utf-8")
    for suffix in (".lines.json", ".truth.jsonl"):
        if (src / f"{name}{suffix}").exists():
            shutil.copyfile(src / f"{name}{suffix}", out / f"{name}{suffix}")
    n_opts = [len(c) for c in prob["types"]]
    return dict(name=name, words=nwords, types=len(n_opts), units=len(prob["units"]), splits=sum(n_opts),
                most_splits=max(n_opts), join=round(pr["join"], 6), half=round(pr["half"], 6))


def main(argv):
    if argv[:1] == ["rebuild"] and len(argv) >= 3:
        src, out = Path(argv[1]), Path(argv[2])
        names = argv[3:] or sorted(p.name[:-len(".lines.json")] for p in src.glob("*.lines.json"))
        for name in names:
            print(json.dumps(rebuild(src, out, name)), flush=True)
    elif argv[:1] == ["priors"] and len(argv) == 2:
        p = Path(argv[1])
        head, q, _, _ = read_head(p.read_text(encoding="utf-8"))
        words = [w for ln in json.loads(p.with_suffix(".lines.json").read_text()) for w in ln]
        print(json.dumps(priors(words, q)))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

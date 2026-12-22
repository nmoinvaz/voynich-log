"""T633. Count one-edit neighbors among T622's page-clustered word tokens."""
import random
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t622_pages as prior
from t295_hidden import one_edit
from vx import glyphs


def select(paras, rare):
    """T622 returns summary counts only. Read the ranking at function return without changing it."""
    state = {}

    def capture(frame, event, arg):
        if frame.f_code is prior.test.__code__:
            frame.f_trace_lines = False
            if event == "return":
                for name in ("top", "ranking", "exposure", "freq"):
                    state[name] = frame.f_locals[name]
            return capture

    saved = sys.gettrace()
    try:
        sys.settrace(capture)
        check = prior.test(paras, 622, rare)
    finally:
        sys.settrace(saved)

    # T622 appends one record per eligible position in paragraph order, without the spelling.
    counts = state["freq"]
    words = ((p["sec"], p["page"], word) for p in paras for line in p["lines"][1:]
             for word in line[1:-1] if (2 <= counts[word] <= 4 if rare else counts[word] == 1))
    spelling = {}
    for row, (section, page, word) in zip(state["ranking"], words, strict=True):
        if row[2:] != (section, page) or row in spelling:
            raise ValueError("T622 rank and token positions disagree")
        spelling[row] = word
    selected = defaultdict(list)
    for row in state["top"]:
        selected[row[2]].append((row[3], spelling[row]))
    return check, selected, state["exposure"]


def measure(paras, rare=False):
    check, selected, pools = select(paras, rare)
    rng = random.Random(633)
    same = cross = same_edit = cross_edit = 0
    edges = {}
    for sec, tokens in selected.items():
        edges[sec] = []
        for (i, (p, w)), (j, (q, v)) in combinations(enumerate(tokens), 2):
            same += p == q
            cross += p != q
            if one_edit(w, v):
                edges[sec].append((i, j))
                same_edit += p == q
                cross_edit += p != q

    null = []
    for _ in range(2000):
        score = 0
        for sec, tokens in selected.items():
            pages = rng.sample(pools[sec], len(tokens))
            score += sum(pages[i] == pages[j] for i, j in edges[sec])
        null.append(score)
    upper = (1 + sum(x >= same_edit for x in null)) / (len(null) + 1)
    return check, same, cross, same_edit, cross_edit, mean(null), upper


def fixture(seed, split):
    pages = []
    alphabet = "adefilmnorst"
    filler = [tuple(glyphs("q" + x * 2 + y * 2 + z * 2 + "n"))
              for x in alphabet for y in alphabet for z in alphabet]
    for i in range(40):
        lines = [[("a",)] * 32]
        lines.extend([("o",), filler.pop(), ("d",)] for _ in range(31))
        pages.append(dict(page=f"sample{i}", sec="H", lines=lines))
    targets = random.Random(seed).sample(pages, 10)
    base = "qokaiinyordn"
    for i, page in enumerate(targets):
        for j, new in enumerate("pm"):
            variant = tuple(glyphs(base[:i + 1] + new + base[i + 2:]))
            target = targets[(i + 1) % 10] if j and split else page
            target["lines"].append([("a",), variant, ("a",)])
    return pages


def controls():
    hits = false = 0
    for seed in range(63300, 63320):
        for split in (False, True):
            moved = split or "--mutate=disperse" in sys.argv
            check, _, _, same, cross, _, p = measure(fixture(seed, moved))
            if check.eligible != 1260 or same + cross != 10:
                raise ValueError(f"Unexpected fixture totals {check.eligible}, {same}, {cross}")
            if split:
                false += p < .01
            else:
                hits += same == 10 and p < .01
    if hits < 18 or false:
        raise SystemExit(f"Control failed before scoring with {hits} detections and {false} false flags")
    return hits, false


def main():
    hits, false = controls()
    repo = Path(sys.argv[1]).resolve()
    prior.T.mx.setup(str(repo), sys.argv[4])
    headers = prior.T.headers(repo)
    texts = {"ZL": prior.T.zl_lines(repo),
             "IT2a": prior.lines_from(repo / "voynich_20261028/data/IT2a-n.txt")}
    expected = {("ZL", False): (1261, 63, .006), ("ZL", True): (1222, 61, .151),
                ("IT2a", False): (1290, 64, .006), ("IT2a", True): (1231, 62, .192)}
    out = ["# T633 · One-edit pairs on the same page", "",
           "The [plan](plan.md) fixes the comparison. All pairs are within an illustration section.",
           "Null means and upper-tail probabilities refer to same-page one-edit counts.", "",
           "| Planted detections / 20 | Dispersed detections / 20 |", "|---:|---:|",
           f"| {hits} | {false} |", "",
           "| Reading | B uses | Eligible | Selected | Same page pairs | One edit | Different page pairs | "
           "One edit | Null mean | Upper p |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    primary = []
    for name, rows in texts.items():
        paras = prior.T.build(rows, "B", headers)
        for rare in (False, True):
            check, same, diff, a, b, avg, p = measure(paras, rare)
            if (check.eligible, check.selected, check.p) != expected[name, rare]:
                raise SystemExit(f"T622 mismatch for {name}, rare={rare}, {check}")
            out.append(f"| {name} | {'2–4' if rare else '1'} | {check.eligible} | {check.selected} | "
                       f"{same} | {a} | {diff} | {b} | {avg:.4f} | {p:.4f} |")
            if not rare:
                primary.append(p)
    verdict = "favored" if max(primary) < .01 else "refuted" if min(primary) > .2 else "undecided"
    print(*out, "", f"The same-page spelling hypothesis is **{verdict}** by the fixed rule.", sep="\n")


if __name__ == "__main__":
    main()

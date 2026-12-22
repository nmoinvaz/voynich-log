"""Split disagreements by form after verifying the frozen controls."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t941_gate import collect, cutoff, distribution, gate, margins, require, save


def recount(lang, zl, it):
    # The alphabetic spelling has one k or t and no other gallows letter.
    counts = defaultdict(Counter)
    for key in zl.keys() & it.keys():
        if lang.get(key[0]) not in ("A", "B") or len(zl[key]) != 1 or len(it[key]) != 1:
            continue
        a, b = zl[key][0][0], it[key][0][0]
        if len(a) != len(b):
            continue
        for u, v in zip(a, b):
            if not re.fullmatch("[a-z]+", u) or len(re.findall("[ktpf]", u)) != 1:
                continue
            pos = re.search("[kt]", u)
            if not pos:
                continue
            i = pos.start()
            if len(u) != len(v) or v[i] not in "kt" or u[:i]+u[i+1:] != v[:i]+v[i+1:]:
                continue
            bench = u[:i].endswith("c") and u[i+1:].startswith("h")
            c = counts[key[0], int(i == int(bench))]
            c["bench" if bench else "plain"] += 1
            if u != v:
                c["flags"] += 1
                c["X"] += int(bench)
    return counts


def score():
    lang, zl, it, frozen = gate(verify=True)
    cov, cells = collect(lang, zl, it, split=True)
    require(margins(cells) == frozen, "changed margins")
    require((cov, cells) == collect(lang, it, zl, split=True), "split symmetry")
    require(cells == recount(lang, zl, it), "independent character count")
    results, detail, tails = [], [], []
    for key, b, p, d in frozen:
        x = cells[key]["X"]
        require(0 <= x <= b and 0 <= d-x <= p, "split bounds")
        detail.append((key[0], lang[key[0]], key[1], b, p, x, d-x))
    for arm in ("AB", "A", "B"):
        rows = [r for r in frozen if lang[r[0][0]] in arm]
        bench = sum(r[1] for r in rows)
        plain = sum(r[2] for r in rows)
        x = sum(cells[r[0]]["X"] for r in rows)
        y = sum(r[3] for r in rows)-x
        w = distribution(rows)
        den, num = sum(w), sum(w[x:])
        mu = sum(Fraction(b*d, b+p) for _, b, p, d in rows)
        require(mu == Fraction(sum(i*v for i, v in enumerate(w)), den), "null mean")
        hit = 20*num <= den
        require(w[x] > 0 and hit == (x >= cutoff(w)), "decision")
        decision = ("supported" if hit else "refuted") if arm == "AB" else "descriptive"
        results.append((arm, len({r[0][0] for r in rows}), len(rows), bench, x, f"{x/bench:.8f}",
                        plain, y, f"{y/plain:.8f}", f"{float(mu):.8f}", f"{num/den:.10f}", decision))
        tails.append((arm, num, den))
    save("strata", "page language initial bench plain bench_mismatch plain_mismatch", detail)
    save("score", "arm pages strata bench X bench_rate plain Y plain_rate expected_X upper_p decision", results)
    save("tails", "arm at_least_X total", tails)
    for row in results:
        print(*row)


if __name__ == "__main__":
    score()

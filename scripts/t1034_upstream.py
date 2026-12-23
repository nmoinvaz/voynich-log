"""T1034 diagnostic, not part of the recount: refit with the unchanged upstream T442b code.

Usage: t1034_upstream.py DL WT OUT
Runs t442b_map.em and t442b_map.table on the recount's own pairs and fold selections, under
whichever Python runs it, and writes OUT/upstream_py<version>.json.
"""
import json, platform, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1034_recount as R  # noqa: E402
import t442b_map as prior  # noqa: E402


def main():
    R.low_priority()
    dl, wt, out = map(Path, sys.argv[1:4])
    text = {r: R.read(dl / "ivtff" / f) for r, f in R.FILES.items()}
    quire = R.quires_of(wt)
    pool = [p for r in ("ZL", "IT2a") for p in R.pairs(text["GC"], text[r], None)]
    rnd = random.Random(R.SEED)
    first = rnd.sample(range(len(pool)), R.CAP)
    rest = sorted(set(range(len(pool))) - set(first))
    rnd.shuffle(rest)

    def solve(q):
        chosen = [i for i in first + rest if q is None or quire.get(pool[i][0]) != q][:R.CAP]
        tab = prior.table(prior.em([pool[i][1:] for i in chosen])[1])[0]
        print(q or "full", file=sys.stderr, flush=True)
        return tab

    tables = {"full": solve(None)}
    counts = dict.fromkeys(("lost", "gained", "spelled"), 0)
    for q in sorted(set(quire.values()) - {""}):
        tables[q] = solve(q)
        for (page, _), (_, ws) in text["GC"].items():
            if quire.get(page) != q: continue
            for w in ws:
                a, b = R.render(w, tables["full"]), R.render(w, tables[q])
                if a != b: counts["lost" if b is None else "gained" if a is None else "spelled"] += 1
    version = f"{sys.version_info[0]}.{sys.version_info[1]}"
    result = dict(python=platform.python_version(), changed=sum(counts.values()), tables=tables, **counts)
    with open(out / f"upstream_py{version}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    print(result["python"], {k: result[k] for k in ("changed", "lost", "gained", "spelled")})


if __name__ == "__main__":
    main()

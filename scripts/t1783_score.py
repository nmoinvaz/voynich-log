"""T1783 score: page-topic shares and the fixed rule. Usage: t1783_score.py JSON_OUT; writes score.md to stdout."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1783_lib as T  # noqa: E402

MARGIN = .03


def cell(ns, pages):
    runs = [T.share(ns, pages, s) for s in T.SEEDS]
    mean = lambda k: sum(r[k] for r in runs) / len(runs)
    shares = [r["share"] for r in runs]
    good = None not in shares
    return {"pages": len(pages), "per": T.words_per_page(pages), "pairs": T.pair_count(pages),
            "link": mean("link"), "beyond": mean("beyond"), "seeds": shares, "share": mean("share") if good else None}


def verdict(it, top):
    if None in it.values() or None in top.values(): return "undecided"
    if all(it[k] > top[k] + MARGIN for k in "AB"): return "supported"
    if any(it[k] <= top[k] for k in "AB"): return "refuted"
    return "undecided"


def main():
    assert (T.OUT / "gate.md").read_text(encoding="utf-8").rstrip().endswith("gate: pass")
    ns = T.base()
    full = lambda pages: [(p, [[ns["cut"](w, 9, 9) for w in l] for l in ls]) for p, ls in pages]
    rows = []
    units = [(name, T.take(f())) for name, f in T.CONTROLS]
    for key in "AB":
        it = T.voy(ns, "IT2a-n", key)
        per = T.words_per_page(it)
        texts = [("IT2a", it, True), ("ZL3b", T.voy(ns, "ZL3b-n", key), False)]
        texts += [(name, T.group(u, per), True) for name, u in units]
        for name, pages, deciding in texts:
            rows.append({"text": name, "as": key, "kind": "grouped", "merge": "none", "deciding": deciding, **cell(ns, pages)})
            rows.append({"text": name, "as": key, "kind": "grouped", "merge": "full", "deciding": False, **cell(ns, full(pages))})
    for name, u in units:
        pages = T.natural([x for x in u if x])
        for merge, p in (("none", pages), ("full", full(pages))):
            rows.append({"text": name, "as": "-", "kind": "natural", "merge": merge, "deciding": False, **cell(ns, p)})
    dec = [r for r in rows if r["deciding"]]
    controls = [n for n, _ in T.CONTROLS]
    it = {r["as"]: r["share"] for r in dec if r["text"] == "IT2a"}
    top = {}
    for k in "AB":
        s = [r["share"] for r in dec if r["as"] == k and r["text"] in controls]
        top[k] = None if None in s else max(s)
    result = verdict(it, top)
    by_seed = []
    for i, seed in enumerate(T.SEEDS):
        a = {r["as"]: r["seeds"][i] for r in dec if r["text"] == "IT2a"}
        b = {}
        for k in "AB":
            s = [r["seeds"][i] for r in dec if r["as"] == k and r["text"] in controls]
            b[k] = None if None in s else max(s)
        by_seed.append((seed, a, b, verdict(a, b)))
    f = lambda x: "undefined" if x is None else f"{x:.4f}"
    print("# T1783 scores\n")
    print("Topic share = 1 - beyond/link, mean of seeds 1783-1787. Links are in bits.\n")
    print("| text | pages as | page kind | merge | deciding | pages | words/page | pairs | link | beyond page topic | topic share | seed min | seed max |")
    print("|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        good = r["share"] is not None
        print(f"| {r['text']} | {r['as']} | {r['kind']} | {r['merge']} | {'yes' if r['deciding'] else 'no'} | {r['pages']} | {r['per']:.1f} | {r['pairs']} | "
              f"{r['link']:.4f} | {r['beyond']:.4f} | {f(r['share'])} | {f(min(r['seeds']) if good else None)} | {f(max(r['seeds']) if good else None)} |")
    print("\n## Rule\n\n| section | IT2a share | highest control share | IT2a minus highest | bar for supported |\n|---|---:|---:|---:|---|")
    for k in "AB":
        d = "undefined" if it[k] is None or top[k] is None else f"{it[k] - top[k]:+.4f}"
        print(f"| {k} | {f(it[k])} | {f(top[k])} | {d} | > +0.03 |")
    print("\n## Each seed alone (not deciding)\n\n| seed | IT2a A | top control A | IT2a B | top control B | verdict |\n|---:|---:|---:|---:|---:|---|")
    for seed, a, b, v in by_seed:
        print(f"| {seed} | {f(a['A'])} | {f(b['A'])} | {f(a['B'])} | {f(b['B'])} | {v} |")
    print(f"\nverdict: {result}")
    Path(sys.argv[1]).write_text(json.dumps({"rows": rows, "verdict": result}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

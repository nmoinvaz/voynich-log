"""T1152: compares the replay with T506's files and F577. Run from the worktree root.
Writes results/t1152/replay/texts.sha256 and prints the comparison."""
import hashlib, json, math, statistics
from pathlib import Path

OLD, NEW = Path("results/t506"), Path("results/t1152/replay/t506")
med = statistics.median


def leaves(x, at=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{at}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{at}[{i}]")
    else:
        yield at, x


def same(a, b):
    return a == b or (a != a and b != b)


texts = sorted(p.name for p in OLD.glob("*.lines.jsonl"))
assert texts == sorted(p.name for p in NEW.glob("*.lines.jsonl"))
sums, equal = [], 0
for n in texts:
    b = (NEW / n).read_bytes(); equal += b == (OLD / n).read_bytes()
    sums.append(f"{hashlib.sha256(b).hexdigest()}  t506/{n}")
(NEW.parent / "texts.sha256").write_text("\n".join(sums) + "\n")
print(f"texts byte-identical: {equal} of {len(texts)}")

old, new = (dict(leaves(json.load(open(d / "t506.json")))) for d in (OLD, NEW))
assert old.keys() == new.keys()
print(f"t506.json values equal: {sum(same(old[k], new[k]) for k in old)} of {len(old)}")
for n in ("t506.json", "t506.log", "quire_types.svg"):
    where = OLD / n
    got = NEW.parent / n if n == "t506.log" else NEW / n
    print(f"{n} byte-identical: {where.read_bytes() == got.read_bytes()}")
md_old, md_new = (OLD / "t506.md").read_text(), (NEW / "t506.md").read_text()
print(f"t506.md matches the old file up to 'Graph:': {md_old.split('Graph:')[0].rstrip() == md_new.rstrip()}")

r = json.load(open(NEW / "t506.json"))


def types(k, L="A"):
    return [med(c) for c in zip(*(x["types"] for x in r[k][L]))]


def span(k):
    t = types(k); return f"{t[0]:g}-{t[-1]:g}"


def falls(k):
    return f"{sum(x['falls'] for x in r[k]['A'])} of {len(r[k]['A'])}"


def missed(trait):
    v = r["voynich"]["A"][0]
    hit = dict(falls=lambda x: x["falls"] == v["falls"],
               new=lambda x: abs(x["new"] - v["new"]) <= max(.25 * v["new"], .03))[trait]
    return f"{sum(not hit(x) for x in r['t503']['A'])} of 5"


shares = [x["new"] for x in r["t503"]["A"]]
rows = [  # where, quantity, old text, replayed text
    ("F577", "Voynich A types, first to last quire", "543-509", span("voynich")),
    ("F577", "T467 types", "591-595", span("t467")),
    ("F577", "T498 types", "589-885", span("t498")),
    ("F577", "T503 types", "590-487", span("t503")),
    ("F577", "narrowing control types", "588-403", span("narrow")),
    ("F577", "T503 rho, A", "-0.83", f"{med(x['rho'] for x in r['t503']['A']):.2f}"),
    ("F577", "T503 seeds with a significant fall", "3 of 5", falls("t503")),
    ("F577", "Voynich A rho", "+0.09", f"{r['voynich']['A'][0]['rho']:+.2f}"),
    ("F577", "T467 seeds that fall", "0 of 5", falls("t467")),
    ("F577", "narrowing control seeds that fall (control passes)", "5 of 5", falls("narrow")),
    ("F577", "fall trait: T503 misses", "3 of 5", missed("falls")),
    ("F577", "new-share trait: T503 misses", "0 of 5", missed("new")),
    ("F577", "traits that join the scorecard", "0", str(sum(r["joins"].values()))),
    ("F577", "A quires of 1,000 tokens or more", "6", str(len(types("voynich")))),
    ("F577", "B quires of 1,000 tokens or more", "3", str(len(types("voynich", "B")))),
    ("t506.md Reading", "T503 new share, lowest-highest seed", "0.618-0.652", f"{min(shares):.3f}-{max(shares):.3f}"),
    ("t506.md Reading", "lowest T467 new share", "0.678", f"{min(x['new'] for x in r['t467']['A']):.3f}"),
    ("t506.md Reading", "Voynich A new share", "0.695", f"{r['voynich']['A'][0]['new']:.3f}"),
    ("t506.md Reading", "T467 new share, median", "0.695", f"{med(x['new'] for x in r['t467']['A']):.3f}"),
]
print("\n| Source | Quantity | Old | Replay | Same |\n|---|---|---|---|---|")
for where, what, a, b in rows:
    print(f"| {where} | {what} | {a} | {b} | {'yes' if a == b else 'NO'} |")

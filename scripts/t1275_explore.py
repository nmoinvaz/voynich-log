"""Exploratory: T686's 4,800 lines rebuilt from T1063's stored 2,800-line runs. No generator run.

Each stored run matches a 1,200-line run up to line 1,199. The four openings of line 1,200 are found by
matching the sha256 of the coded openings that T686 records in check.json.
Usage: t1275_explore.py OUTDIR"""
import hashlib, itertools, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1275_recount as r

SEEDS = ("19", "1", "2", "3")


def letters(names):
    return dict(zip(names, "qCHodystkpf"))


def coded_sha(pages):
    names = r.commonest(pages)
    short = letters(names)
    paras = ["".join(short.get(r.BENCH.get(g, g), "X") for g in p) for p in pages]
    return hashlib.sha256(json.dumps([names, paras]).encode()).hexdigest()


def chunk(run):
    return [run[i:i + 29] for i in range(0, len(run), 29)]


def main(out):
    saved = json.loads((r.ROOT / "results/t686/check.json").read_text())["sha256"]["coded"]
    heads = {}
    for s in SEEDS:
        path = r.ROOT / f"results/t1063/replay/selfcite_seed{s}.lines.jsonl"
        heads[s] = ["".join(json.loads(l)[0]) for l in path.read_text().split("\n")[:1199]]
        heads[s] = [r.TOK.findall(w)[0] for w in heads[s]]
    stored = [g for p in r.timm()[1] for g in p]
    assert heads["19"] == stored[:1199]
    assert coded_sha(chunk(stored)) == saved["First 1,200 lines"]

    symbols = sorted(set(stored) | {g for h in heads.values() for g in h})
    found = []
    for last in itertools.product(symbols, repeat=3):
        runs = [stored] + [heads[s] + [g] for s, g in zip(SEEDS[1:], last)]
        if coded_sha([p for run in runs for p in chunk(run)]) == saved["Timm 4,800 lines"]:
            found.append(last)
    assert found, "no choice of the three openings matches"
    result = dict(matching_last_openings=found, variants=[])
    for last in found:
        runs = [stored] + [heads[s] + [g] for s, g in zip(SEEDS[1:], last)]
        pages = [p for run in runs for p in chunk(run)]
        names = r.commonest(pages)
        result["variants"].append(dict(last=last, same=r.same_opening(pages)))
    runs = [stored] + [heads[s] + [g] for s, g in zip(SEEDS[1:], found[0])]
    pages = [p for run in runs for p in chunk(run)]
    names = r.commonest(pages)
    paras = r.code(pages, names)
    refs, gate = r.gate(paras, names + ["other"])
    table = r.score(paras, list(refs))
    result.update(paragraphs=len(paras), lines=sum(map(len, paras)), classes=names, gate=gate,
                  score=r.summary(table), rows=table, same=r.same_opening(pages), miz=r.opening_mi(pages),
                  seeds={s: dict(same=r.same_opening(chunk(run)), miz=r.opening_mi(chunk(run)))
                         for s, run in zip(SEEDS, runs)})
    (out / "explore.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

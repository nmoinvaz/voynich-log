"""T1772: T1769's start families against surrogates that keep each text's letter order. Plan: results/t1772/plan.md.
Usage: t1772.py gate OUT | part K OUT PARTS | control OUT PARTS | score OUT"""
import bisect, collections, itertools, json, random, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1769 as old  # noqa: E402

ARGV = old.ARGV
SEED, NEGSEED, TRIES, ORDERS, SHARDS = 1772, 1773, 1000, (1, 2), 2
T1769 = Path(__file__).resolve().parent.parent / "results/t1769"


def chain(counts, order):
    """Token-weighted transitions. The state is the last `order` letters, None before the start; None next ends the word."""
    trans = {}
    for w, n in counts.items():
        state = (None,) * order
        for s in w + (None,):
            row = trans.setdefault(state, {})
            row[s] = row.get(s, 0) + n
            state = state[1:] + (s,)
    return {k: (list(r), list(itertools.accumulate(r.values()))) for k, r in trans.items()}


def endless(table):
    """The same chain with the end removed; a state that can only end has no row."""
    out = {}
    for k, (letters, cum) in table.items():
        row = [(s, c - p) for s, c, p in zip(letters, cum, [0] + cum) if s is not None]
        if row: out[k] = ([s for s, _ in row], list(itertools.accumulate(n for _, n in row)))
    return out


def draw(table, open_table, length, order, rnd, stats):
    rand, find, start = rnd.random, bisect.bisect, (None,) * order
    for _ in range(TRIES):
        state, out = start, []
        while True:
            letters, cum = table[state]
            s = letters[find(cum, rand() * cum[-1])]
            if s is None:
                if len(out) == length: return tuple(out)
                break
            if len(out) == length: break
            out.append(s); state = state[1:] + (s,)
    stats["fallbacks"] += 1
    state, out = start, []
    while len(out) < length:
        if state not in open_table:
            state, out = start, []
            continue
        letters, cum = open_table[state]
        s = letters[find(cum, rand() * cum[-1])]
        out.append(s); state = state[1:] + (s,)
    return tuple(out)


def surrogate(counts, table, open_table, order, rnd, stats):
    out, used = {}, set()
    for w, n in counts.items():
        for _ in range(TRIES):
            s = draw(table, open_table, len(w), order, rnd, stats)
            if len(s) < 3 or s not in used: break
            stats["redrawn"] += 1
        else:
            stats["merged"] += 1
        used.add(s); out[s] = out.get(s, 0) + n
    return out


def measure(toks):
    toks = toks[:old.TOKENS]; counts = collections.Counter(toks); f, g, el = old.shares(counts)
    res = dict(F=f, G=g, tokens=len(toks), types=len(counts), eligible=el)
    for order in ORDERS:
        table = chain(counts, order); open_table = endless(table)
        rnd, stats = random.Random(SEED), dict(fallbacks=0, redrawn=0, merged=0)
        null = [old.shares(surrogate(counts, table, open_table, order, rnd, stats)) for _ in range(old.SURR)]
        fm, gm = statistics.mean(x[0] for x in null), statistics.mean(x[1] for x in null)
        res[f"o{order}"] = dict(F_null=fm, G_null=gm, F_sd=statistics.stdev(x[0] for x in null),
                                E_start=f - fm, E_end=g - gm, **stats)
    return res


def text(name):
    if name == "+planted": return old.plant(old.bible("Latin")[:old.TOKENS])
    if name == "+negative":
        counts = collections.Counter(old.bible("Latin")[:old.TOKENS]); table = chain(counts, 1)
        fake = surrogate(counts, table, endless(table), 1, random.Random(NEGSEED), collections.Counter())
        return [w for w, n in fake.items() for _ in range(n)]
    return old.bible(name)


def check_shares(name, res, before):
    """F, G and the eligible count do not use surrogates, so they must equal T1769's."""
    for k in ("F", "G", "tokens", "types", "eligible"):
        if res[k] != before[k]: raise SystemExit(f"{name}: {k} is {res[k]}, T1769 had {before[k]}")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def gate(out):
    ok = old.gate(out); md = out / "gate.md"
    md.write_text(md.read_text(encoding="utf-8").replace("## T1769", "## T1772"), encoding="utf-8")
    return ok


def part(k, out, parts):
    names = load(out / "gate.json")["selected"] + ["+planted", "+negative"]
    res = {}
    for name in names[k::SHARDS]:
        res[name] = measure(text(name)); print(name, file=sys.stderr, flush=True)
    old.write_json(parts / f"part_{k}.json", res)
    return True


def control(out, parts):
    gatej, before = load(out / "gate.json"), load(T1769 / "control.json")
    res = {}
    for k in range(SHARDS): res.update(load(parts / f"part_{k}.json"))
    planted, negative = res.pop("+planted"), res.pop("+negative")
    if sorted(res) != sorted(gatej["selected"]): raise SystemExit("parts do not hold the selected texts")
    for s, v in res.items(): check_shares(s, v, before["languages"][s])
    check_shares("planted", planted, before["planted"])
    names = gatej["counted"]; top = max(names, key=lambda s: res[s]["o1"]["E_start"]); best = res[top]["o1"]["E_start"]
    pe, ne = planted["o1"]["E_start"], negative["o1"]["E_start"]
    pos, neg = pe > best, abs(ne) <= .02
    md = ["## T1772 controls\n", "| Control | F | Surrogate F | E2_start | Bar | Result |", "|---|---:|---:|---:|---|---|",
          f"| Positive: Latin, tokens bare or prefixed | {planted['F']:.4f} | {planted['o1']['F_null']:.4f} | {pe:+.4f} "
          f"| above {best:+.4f} ({top}, largest of {len(names)}) | {'pass' if pos else 'FAIL'} |",
          f"| Negative: Latin's own letter chain | {negative['F']:.4f} | {negative['o1']['F_null']:.4f} | {ne:+.4f} "
          f"| within .02 of 0 | {'pass' if neg else 'FAIL'} |",
          f"\nCounted languages at or above the planted E2_start: {sum(res[s]['o1']['E_start'] >= pe for s in names)}.",
          f"\nControls: {'pass' if pos and neg else 'control-failed'}."]
    old.write(out / "control.md", md)
    old.write_json(out / "control.json", dict(languages=res, planted=planted, negative=negative, passed=pos and neg))
    return pos and neg


def score(out):
    gatej, ctl = load(out / "gate.json"), load(out / "control.json")
    if not ctl["passed"]: return False
    before = load(T1769 / "score.json")["voynich"]
    res, names = ctl["languages"], gatej["counted"]
    voy = {k: measure(old.voynich(k)) for k in old.VOY}
    for k, v in voy.items(): check_shares(k, v, before[k])
    best = max(res[s]["o1"]["E_start"] for s in names)
    low, high = min(v["o1"]["E_start"] for v in voy.values()), max(v["o1"]["E_start"] for v in voy.values())
    above = [s for s in names if res[s]["o1"]["E_start"] > high]
    verdict = "supported" if low > best else "refuted" if len(above) >= 5 else "mixed"
    md = ["## T1772 score\n", "| Deciding value | Value | Bar | Met |", "|---|---:|---|---|"]
    md += [f"| E2_start {k} | {v['o1']['E_start']:+.4f} | above {best:+.4f} for supported "
           f"| {'yes' if v['o1']['E_start'] > best else 'no'} |" for k, v in voy.items()]
    md += [f"| Counted languages above both transcriptions | {len(above)} | at least 5 for refuted | {'yes' if len(above) >= 5 else 'no'} |",
           f"\nVerdict under the plan's rule: **{verdict}**."]
    texts = dict(res, **voy)
    for order, label in ((1, "First-order chain (deciding)"), (2, "Second-order chain (not deciding)")):
        o = f"o{order}"
        md += [f"\n### {label}, by E2_start\n",
               "| Text | Counted | F | Surrogate F (SD) | E2_start | G | Surrogate G | E2_end | E2_start - E2_end "
               "| Types | Eligible | Redrawn | Merged | Fallbacks | Counted languages with higher E2_start |",
               "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for s, v in sorted(texts.items(), key=lambda x: (-x[1][o]["E_start"], x[0])):
            c = v[o]
            md.append(f"| {s} | {'yes' if s in names else 'no'} | {v['F']:.4f} | {c['F_null']:.4f} ({c['F_sd']:.4f}) "
                      f"| {c['E_start']:+.4f} | {v['G']:.4f} | {c['G_null']:.4f} | {c['E_end']:+.4f} "
                      f"| {c['E_start'] - c['E_end']:+.4f} | {v['types']} | {v['eligible']} | {c['redrawn']} | {c['merged']} "
                      f"| {c['fallbacks']} | {sum(res[x][o]['E_start'] > c['E_start'] for x in names)} |")
    old.write(out / "score.md", md)
    old.write_json(out / "score.json", dict(voynich=voy, verdict=verdict, best_counted=best, above_both=above))
    return True


if __name__ == "__main__":
    mode, args = ARGV[1], ARGV[2:]
    if mode == "part":
        ok = part(int(args[0]), Path(args[1]), Path(args[2]))
    else:
        ok = {"gate": gate, "control": control, "score": score}[mode](*map(Path, args))
    sys.exit(0 if ok else 3)

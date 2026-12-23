"""Apply reviewed conventions to an independent IVTFF recount."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from statistics import fmean, pstdev, stdev
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1303_blind as blind

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT/"results/t442/t442b_tables.json"


def read_paragraphs(path, table=None):
    result = {}
    for line in path.read_text().splitlines():
        loc = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&/!]?P\w?>\s*(.*)", line)
        if not loc:
            continue
        key = loc[1], int(loc[2])
        if key in result:
            raise ValueError(key)
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", loc[3])
        text = re.sub(r"<!.*?>|<@[^>]*>|[{}]", "", text)
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"<[^>]*>|\s", "", text)
        values = []
        for token in re.split(r"[,.]+", text):
            if not token:
                continue
            if table:
                token = "".join(table.get(u, "?") for u in re.findall(r"@\d{3};|.", token))
            values.append(token if re.fullmatch("[a-z]+", token) else "")
        result[key] = values
    return result


def plants(zl, inv, stage):
    keys = [k for k in inv if zl[k] and zl[k][0] and zl[k][-1]]
    pools = defaultdict(list)
    ids = [[], []]
    for k in keys:
        pools[inv[k][0]].append(blind.final(zl[k][-1]))
        ids[0].append((k, len(zl[k])-1))
        ids[1].extend((k, i) for i, w in enumerate(zl[k]) if w)
    choices = {}
    rng = Random(659)
    rows = []
    order = [(j, i) for j in (0, 1) for i in range(1, 21)]
    if stage >= 1:
        order.sort(key=lambda v: v[1])
    for arm, trial in order:
        pop = ids[arm]
        size = (len(pop)+10)//20 if stage >= 3 else round(.05*len(pop))
        loss = [0, 0]
        for k, i in rng.sample(pop, size):
            s, g = inv[k][0], blind.final(zl[k][i])
            if stage >= 2:
                if (s, g) not in choices:
                    choices[s, g] = [x for x in pools[s] if x != g]
                if rng.choice(choices[s, g]) == g:
                    raise ValueError("unchanged replacement")
            else:
                while rng.choice(pools[s]) == g:
                    pass
            loss[0] += i == 0
            loss[1] += i == len(zl[k])-1
        gap = 100*(loss[0]-loss[1])/len(keys)
        rows.append((stage, ("Last", "All")[arm], trial, len(pop), size, gap,
                     int(gap <= -4 if not arm else abs(gap) < 2)))
    return rows


def bootstrap(pages, index):
    rng = Random(653)
    frames = list(pages.values())
    sims = []
    for _ in range(2000):
        last, first, total = map(sum, zip(*rng.choices(frames, k=len(frames))))
        sims.append(100*(last/total-first/total))
    rng = Random(130301+index)
    reboots = [blind.limits(sorted(rng.choices(sims, k=2000))) for _ in range(2000)]
    return (*blind.limits(sorted(sims)), *(3*stdev(x) for x in zip(*reboots)))


def scores(streams, inv, out):
    agreed, lines = set(), []
    for key, (sec, n) in inv.items():
        triple = [d.get(key, []) for d in streams]
        tally = Counter(inventory=1)
        if all(row and row[-1] for row in triple):
            tally.update(blind.endpoints(triple))
            if tally["unanimous"]:
                agreed.add(key)
            if tally["lines"]:
                for j, label in ((0, "initial_first"), (-1, "initial_last")):
                    tally[label] = int(len({blind.GLYPH.match(v[j])[0] for v in triple}) == 1)
        lines.append((key, sec, n, tally))
    blind.save(out/"loci.csv", "page line section source "+" ".join(blind.FIELDS),
               [(*k, s, n, *(t[v] for v in blind.FIELDS)) for k, s, n, t in lines])
    rows = []
    for i, group in enumerate(blind.GROUPS):
        pages = defaultdict(lambda: [0, 0, 0])
        totals = Counter()
        for (page, _), sec, _, t in lines:
            if sec not in group:
                continue
            totals.update(t)
            if t["lines"]:
                for j, name in enumerate(("last", "first", "lines")):
                    pages[page][j] += t[name]
        rows.append((group, *(totals[k] for k in blind.FIELDS), len(pages), *bootstrap(pages, i),
                     totals["initial_first"], totals["initial_last"]))
    blind.save(out/"summary.csv", "group "+" ".join(blind.FIELDS)+
               " pages low high tol_low tol_high initial_first initial_last", rows)
    return agreed


def positioned(path, agreed):
    allowed, selected = set(), {}
    for raw in path.read_text().splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=[AB]", raw)
        if h:
            allowed.add(h[1])
        row = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not row or row[1] not in allowed:
            continue
        key = row[1], int(row[2])
        if agreed is not None and key not in agreed:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", row[3])
        end = "<$>" in text
        text = re.sub(r"<[^>]*>|[{}]", "", text.replace("<->", ".|."))
        tokens, gaps = [], set()
        for part in re.split("[.,]", text):
            if part == "|":
                gaps.add(len(tokens))
            elif re.fullmatch("[a-z]+", part):
                tokens.append(tuple(blind.GLYPH.findall(part)))
        if tokens:
            selected[key] = []
            for i, tok in enumerate(tokens, 1):
                if len(tok) < 2 or (i == len(tokens) and end):
                    continue
                pos = "line" if i == len(tokens) else "gap" if i in gaps else "in"
                selected[key].append((tok[:-1], tok[-1], pos))
    return selected


def centered(lines):
    # Compute the full smoothed m residual, including the constant pseudocount.
    groups = defaultdict(list)
    alphabet = set()
    for tokens in lines.values():
        for head, last, pos in tokens:
            groups[head].append((last, pos))
            alphabet.add(last)
    scans, denom = [], 0
    for group in groups.values():
        if len(group) < 2:
            continue
        positions = [p for _, p in group]
        n, k = positions.count("in"), positions.count("line")
        ix = [i for i, (g, _) in enumerate(group) if g == "m"]
        denom += k if n else 0
        scans.append((positions, ix, k/(n+len(alphabet)/2) if n and k else 0))
    rng = Random(375)
    sims = []
    for trial in range(501):
        residual = 0.
        for pos, ix, scale in scans:
            if trial:
                pos = pos[:]
                rng.shuffle(pos)
            if scale:
                mpos = [pos[j] for j in ix]
                residual += mpos.count("line") - scale*(mpos.count("in") + .5)
        sims.append(residual/denom)
    excess = sims[0]-fmean(sims[1:])
    return denom, excess, excess/pstdev(sims[1:])


def run(dl, out):
    blind.fixtures()
    out.mkdir(parents=True, exist_ok=False)
    table = dict(csv.reader(sys.stdin, delimiter="\t"))
    if not table:
        raise ValueError("Pipe the GC table from jq as TSV")
    paths = [dl/"ivtff"/(name+"-n.txt") for name in ("ZL3b", "IT2a", "GC2a")]
    zl, inv = blind.read(paths[0])
    initial = [zl, blind.read(paths[1])[0], blind.read(dl/"ivtff_eva/GC-eva.txt")[0]]
    actual = [read_paragraphs(p, table if i == 2 else None) for i, p in enumerate(paths)]
    audit = []
    for name, a, b in zip(blind.EDITIONS, initial, actual):
        audit.append((name, sum(k not in b for k in inv), sum(a.get(k) != b.get(k) for k in inv)))
    blind.save(out/"alignment.csv", "edition missing changed_token_lists", audit)
    blind.save(out/"map.csv", "file sha256 entries", [(MAP.name, sha256(MAP.read_bytes()).hexdigest(), len(table))])
    n, _ = blind.controls(actual[0], inv)
    all_plants = [row for stage in range(4) for row in plants(actual[0], inv, stage)]
    blind.save(out/"plants.csv", "stage arm trial positions sampled gap passed", all_plants)
    print("self", n, "plants", sum(r[-1] for r in all_plants[-40:]), flush=True)
    assert sum(r[-1] for r in all_plants[-40::2]) == 20
    assert sum(r[-1] for r in all_plants[-39::2]) >= 18
    agreed = scores(actual, inv, out)
    models = []
    for label, subset in (("Original", None), ("Unanimous", agreed)):
        for name, path, ref in zip(("ZL3b", "IT2a"), paths, (.142, .152)):
            lines = positioned(path, subset)
            if subset is not None:
                assert lines.keys() == agreed
            n, x, z = centered(lines)
            models.append((label, name, len(lines), n, x, z, ref, 100*(x/ref-1)))
            print(models[-1], flush=True)
    blind.save(out/"model.csv", "sample edition lines scored excess z baseline change", models)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))

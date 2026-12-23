"""T1585 recount of T816: rebuild T813's layouts, check them, draw T790's null by batch and summarize. Plan: results/t1585/plan.md.
Usage: t1585_recount.py DL_DIR WORK_DIR OUT_DIR    WORK_DIR gets the rebuilt layouts, OUT_DIR the results."""
import csv, hashlib, json, random, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import t790_phrase as t790

VARIANTS = ("V0", "V1", "V2", "V3", "V4")
NBATCH, NDRAW, NLONG, NBOOT = 25, 20, 1000, 2000
P_LINE = re.compile(r"(<(f[0-9a-z]+)\.(\d+),[@+*=~&]?P\w?>\s*)(.*)")
LOCUS = re.compile(r"<f[0-9A-Za-z]+\.\d+,[^>]*>")


def second_branch(line):
    """The line with the second branch of every [a:b] group outside comments, and the group count."""
    if not LOCUS.match(line): return line, 0
    parts, n = re.split(r"(<![^>]*>)", line), 0
    for i in range(0, len(parts), 2):
        parts[i], k = re.subn(r"\[[^\]:]*:([^\]:]*)(?::[^\]]*)?\]", r"\1", parts[i]); n += k
    return "".join(parts), n


def split_at(line, blocks):
    """The P line rewritten as one line per run of words that no blocking token interrupts."""
    body = line.rstrip("\r\n"); eol = line[len(body):]
    m = P_LINE.match(body)
    if not m: return [line]
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    runs, cut = [[]], False
    for tok in t.split("."):
        if re.fullmatch(r"[a-z]+", tok): runs[-1].append(tok)
        elif tok and blocks(tok): runs.append([]); cut = True
    if not cut: return [line]
    return [m[1] + ".".join(r) + eol for r in runs if r]


def build(source, variant, reading):
    lines = source.decode("utf-8").splitlines(keepends=True); groups = 0
    if reading == "ZL3b" and variant in ("V1", "V4"):
        done = [second_branch(l) for l in lines]; lines = [l for l, _ in done]; groups = sum(n for _, n in done)
    blocks = {"V2": lambda t: "?" in t, "V3": lambda t: True, "V4": lambda t: "?" in t}.get(variant)
    if blocks: lines = [x for l in lines for x in split_at(l, blocks)]
    return "".join(lines).encode("utf-8"), groups


def inputs(variant):
    with open(ROOT / f"results/t813/{variant}/inputs.csv", newline="") as f:
        return {r["file"]: r for r in csv.DictReader(f)}


def layouts(dl, work):
    pages, rows = {}, []
    for v in VARIANTS:
        want = inputs(v)
        for rd in t790.READINGS:
            name = t790.FILE[rd]; source = (dl / "ivtff" / name).read_bytes()
            assert hashlib.sha256(source).hexdigest() == want[name]["source_sha256"], (name, "source digest")
            data, groups = build(source, v, rd)
            assert groups == int(want[name]["groups"]), (v, rd, "groups", groups)
            (work / v).mkdir(parents=True, exist_ok=True); (work / v / name).write_bytes(data)
            pages[v, rd] = t790.load(work / v / name)
            got = t790.counts(pages[v, rd])
            assert got == json.loads((ROOT / f"results/t813/{v}/counts_{rd}.json").read_text()), (v, rd, "counts", got)
            digest = hashlib.sha256(data).hexdigest() == want[name]["input_sha256"]
            score = json.loads((ROOT / f"results/t813/{v}/score.json").read_text())["cells"][rd]
            for c in t790.CELLS:
                g = t790.gate(pages[v, rd], c)
                ref = json.loads((ROOT / f"results/t813/{v}/gate_{rd}_{c}.json").read_text())
                assert g == ref, (v, rd, c, "seed 790 gate")
                x = t790.stat([t790.stream(p[2]) for p in t790.cell(pages[v, rd], c)])[0]
                assert x == score[c]["X"], (v, rd, c, "X", x)
                rows.append(dict(variant=v, reading=rd, cell=c, file_digest=int(digest), groups=groups, **got[c], X=x,
                                 original_bar=round(g["bar"], 4), detected=g["detected"], gate_equal=1))
            print("layout", v, rd, "digest", "equal" if digest else "differs", flush=True)
    return pages, rows


def seeds():
    rng, out = random.Random(816), []
    while len(out) < NBATCH + 2:
        s = rng.getrandbits(64)
        if s not in out and s not in (790, 816000): out.append(s)
    return out


def pct(v, p):
    s = sorted(v); x = p * (len(s) - 1); i = int(x)
    return s[i] + (x - i) * (s[min(i + 1, len(s) - 1)] - s[i])


def draw(streams, sd):
    batches = [t790.bases(streams, random.Random(s))[0] for s in sd[:NBATCH]]
    rng, long = random.Random(sd[NBATCH]), []
    for _ in range(NLONG // t790.NRUN): long += t790.bases(streams, rng)[0]
    return dict(batches=batches, long=long)


def summarize(x, d, boot_seed):
    bars = [t790.pct95(b) for b in d["batches"]]
    rng = random.Random(boot_seed)
    boot = [t790.pct95(rng.choices(d["long"], k=NLONG)) for _ in range(NBOOT)]
    wins = sum(t790.above(x, b) for b in bars)
    return bars, dict(long95=round(t790.pct95(d["long"]), 4), boot05=round(pct(boot, .05), 4), boot95=round(pct(boot, .95), 4),
                      batch05=round(pct(bars, .05), 4), batch50=round(pct(bars, .5), 4), batch95=round(pct(bars, .95), 4),
                      wins=wins, share=round(wins / NBATCH, 4), boot_sd=round(statistics.pstdev(boot), 6))


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def label(cell, share):
    if cell != "B": return ""
    return "stable above" if share >= .95 else "stable below" if share <= .05 else "draw-dependent"


def call(cells):
    b = [r for r in cells if r["variant"] == "V0" and r["cell"] == "B"]
    if any(r["label"] == "draw-dependent" or r["X"] <= r["long95"] for r in b): return "supported"
    if all(r["label"] == "stable above" and r["X"] > r["long95"] for r in b): return "refuted"
    return "undecided"


def main(dl, work, out):
    (out / "draws").mkdir(parents=True, exist_ok=True)
    assert t790.NRUN == NDRAW
    pages, lay = layouts(dl, work)
    write_csv(out / "layout.csv", lay)
    sd = seeds(); made, cells, batches = {}, [], []
    for r in lay:
        v, rd, c = r["variant"], r["reading"], r["cell"]
        streams = [t790.stream(p[2]) for p in t790.cell(pages[v, rd], c)]
        key = hashlib.sha256(json.dumps(streams).encode()).hexdigest()
        if key not in made:
            stem = f"{v}_{rd}_{c}"; made[key] = stem, draw(streams, sd)
            (out / "draws" / f"{stem}.json").write_text(json.dumps(made[key][1], separators=(",", ":")) + "\n")
            print("drawn", stem, flush=True)
        stem, d = made[key]
        bars, s = summarize(r["X"], d, sd[NBATCH + 1])
        cells.append(dict(variant=v, reading=rd, cell=c, X=r["X"], original_bar=r["original_bar"], **s, label=label(c, s["share"]), draws=stem))
        batches += [dict(variant=v, reading=rd, cell=c, batch=i + 1, seed=sd[i], bar=round(b, 4), above=int(t790.above(r["X"], b)))
                    for i, b in enumerate(bars)]
    write_csv(out / "cells.csv", cells); write_csv(out / "batches.csv", batches)
    (out / "seeds.json").write_text(json.dumps(sd) + "\n")
    ab = sum(not s.endswith("pooled") for s, _ in made.values())
    (out / "decision.txt").write_text(f"call {call(cells)}\ndistinct inputs {len(made)}\ndistinct A or B inputs {ab}\n")
    print("call", call(cells), "distinct", len(made), flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))

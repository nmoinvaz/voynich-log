"""Decode texts with their best chant key (chant_key.py solver) and search Cantus for exact runs.

Rule fixed before running: measure = share of decoded 10-note windows (within lines) found exactly
in Cantus; 8 and 12 and the longest run are also reported. Voynich B matches the library beyond
chance only if it beats Timm, Macer and Voynich B shuffled within lines, each decoded with its own
best key. Reference: 300 real chants searched against the library without their own records.
Usage: chant_lib.py REPO BIBLES WORK DL
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import chant_key as ck  # noqa: E402
import chant_match as cm  # noqa: E402
import datatypes_screen as ds  # noqa: E402
import song_check as sc  # noqa: E402

NS, PRIMARY = (8, 10, 12), 10


def grams(seqs, n):
    for k, s in enumerate(seqs):
        for i in range(len(s) - n + 1):
            yield k, i, s[i:i + n]


def longest(s, i, mel, j):
    k = 0
    while i + k < len(s) and j + k < len(mel) and s[i + k] == mel[j + k]:
        k += 1
    return k


if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    chants = cm.chant_melodies(ds.chants())
    mel = [m for m, _ in chants]
    r = random.Random(0); held = set(r.sample(range(len(mel)), 600))
    L, u = ck.model([m for i, m in enumerate(mel) if i not in held])
    ref_idx = set(random.Random(1).sample(range(len(mel)), 300))
    lib = [m for i, m in enumerate(mel) if i not in ref_idx]
    lib_rows = [row for i, (_, row) in enumerate(chants) if i not in ref_idx]

    lang = {}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]
    vl = [(loc, ws) for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt") if lang.get(loc.split(".")[0]) == "B"]
    vb = [[g for w in ws for g in w] for _, ws in vl]
    timm = [[g for w in l.split() for g in sc.TOK.findall(w)] for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#")]
    timm = [x for x in timm if len(x) >= 3]
    mac = []
    for row in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]:
        t = re.sub(r"[^a-z]", "", row.split("\t")[-1].lower().replace("v", "u").replace("j", "i"))
        if t: mac.append(list(t))
    shuf = [random.Random(0).sample(x, len(x)) for x in vb]

    saved = json.load(open(Path(sys.argv[3]) / "chant_key_best.json"))
    decoded = {}
    for name, lines in (("Voynich B (saved key)", vb), ("Timm generator", timm), ("Macer (Latin)", mac),
                        ("Voynich B shuffled in lines", shuf)):
        if name.startswith("Voynich B (saved"):
            key = saved
        else:
            pr = ck.Problem(lines, L, u); _, _, f, _ = pr.solve()
            key = {s: ck.PITCH[f[i]] for i, s in enumerate(pr.syms)}
        decoded[name] = ["".join(key[g] for g in l if g in key) for l in lines]
        print(f"decoded {name}", file=sys.stderr, flush=True)
    decoded["Real chants vs the rest (reference)"] = [mel[i] for i in sorted(ref_idx)]
    if "--surrogate" in sys.argv:  # exploratory, added after the first run
        from collections import Counter, defaultdict
        import math
        src = decoded["Voynich B (saved key)"]
        nxt = defaultdict(Counter)
        for x in src:
            x = "^^" + x
            for i in range(2, len(x)):
                nxt[x[i - 2:i]][x[i]] += 1
        for seed in range(3):
            rr = random.Random(seed); out = []
            for x in src:
                y = "^^"
                while len(y) - 2 < len(x):
                    c = nxt.get(y[-2:])
                    if not c: break
                    y += rr.choices(list(c), list(c.values()))[0]
                out.append(y[2:])
            decoded[f"Surrogate with the decoded Voynich's own 3-note stats (seed {seed})"] = out
        print("| Text | Notes | Note entropy (bits) | Next-note bits | Two commonest notes |\n|---|---:|---:|---:|---:|")
        for name, seqs in decoded.items():
            c1 = Counter(ch for x in seqs for ch in x); n1 = sum(c1.values())
            c2 = Counter(x[i:i + 2] for x in seqs for i in range(len(x) - 1)); c0 = Counter(x[i] for x in seqs for i in range(len(x) - 1))
            H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
            two = sum(v for _, v in c1.most_common(2)) / n1
            print(f"| {name} | {n1:,} | {H(c1):.2f} | {H(c2) - H(c0):.2f} | {two:.0%} |")
        print()

    rates = {name: {} for name in decoded}
    first = {}
    for n in NS:
        table = set()
        for k, i, g in grams(lib, n):
            table.add(g)
            if n == NS[0] and g not in first: first[g] = (k, i)
        for name, seqs in decoded.items():
            tot = hit = 0
            for _, _, g in grams(seqs, n):
                tot += 1; hit += g in table
            rates[name][n] = hit / max(tot, 1)
        del table
    best = {}
    for name, seqs in decoded.items():
        top = (0, None)
        for k, i, g in grams(seqs, NS[0]):
            if g in first:
                c, j = first[g]; top = max(top, (longest(seqs[k], i, lib[c], j), (k, i, c, j)), key=lambda x: x[0])
        best[name] = top
    print("| Text | 8-note windows in Cantus | 10-note | 12-note | Longest exact run |\n|---|---:|---:|---:|---:|")
    for name in decoded:
        print(f"| {name} | {rates[name][8]:.1%} | {rates[name][10]:.1%} | {rates[name][12]:.2%} | {best[name][0]} |")
    v = rates["Voynich B (saved key)"][PRIMARY]
    ctrl = max(rates[n][PRIMARY] for n in ("Timm generator", "Macer (Latin)", "Voynich B shuffled in lines"))
    print(f"\nverdict at {PRIMARY} notes: {'beyond chance' if v > ctrl else 'no better than the controls'} (Voynich {v:.1%}, best control {ctrl:.1%})")
    n, (k, i, c, j) = best["Voynich B (saved key)"]
    row = lib_rows[c]
    print(f"Voynich longest run: line {vl[k][0]}, {n} notes `{decoded['Voynich B (saved key)'][k][i:i + n]}` = "
          f"'{' '.join(row['full_text'].split()[:6])}' ({row['genre_id']}, {row['source_id']} f.{row['folio']})")

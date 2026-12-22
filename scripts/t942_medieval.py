"""T942 beside: the hapax edge statistics on T652's medieval manuscripts with real lines. No verdict.
Usage: t942_medieval.py REPO DL OUTDIR MEDDL [counts | run]
MEDDL holds t652_berlin, t652_herne, t652_endp, t652_vienna25 (fetched as results/t652/sources.md says). Refuses unless the file
hashes equal results/t652/SHA256SUMS. A line is set aside when it is the first line of its block or opens with a pilcrow; a first
word that continues the line above (marked, joined or rare as T652 filters it) is dropped with the fragment it completes, and such
lines leave E_first or E_last. Blocks are the pages of the within-block shuffle. counts never computes E."""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t652_sources as src
import t942_hapax as H

old = src.old
STATS = H.STATS


def lines_of(key, block, vocab, count):
    """[(words, first_ok, last_ok)] for one block; first_ok and last_ok say whether the line may count for E_first and E_last."""
    out = []
    for i, ln in enumerate(block):
        text, tokens = ln[0], list(ln[1]); first = i == 0 or text.startswith(("¶", "⁋")); cont = False
        if key[0] in "PH":
            if not first:
                prev, before = block[i - 1][0], block[i - 1][1]
                cont = prev.endswith(tuple("-‐‑⸗=¬")) or vocab[before[-1] + tokens[0]] > vocab[tokens[0]] or (not vocab[tokens[0]] and not old.unicodedata.category(prev[-1]).startswith("P"))
            nxt = False
        else:
            prev_f, nxt = ln[2], ln[3]; cont = bool(prev_f or (i and block[i - 1][3]))
        if cont: tokens = tokens[1:]; count["continued"] += 1
        if key[0] not in "PH" and nxt and tokens: tokens = tokens[:-1]
        if cont and out and key[0] in "PH": out[-1][0] = out[-1][0][:-1]; out[-1][2] = False
        if not tokens: count["empty"] += 1; continue
        out.append([tokens, not first and not cont, not first and not nxt])
        count["first_lines" if first else "later"] += 1
    return out


def witnesses(dl):
    hashes = src.manifest(dl)
    if hashes != (src.ROOT / "SHA256SUMS").read_text(): sys.exit("input hashes differ from results/t652/SHA256SUMS")
    raw, excluded = defaultdict(list), Counter()
    src.vienna(dl, raw); src.berlin(dl, raw, excluded); src.paris(dl, raw, excluded); src.herne(dl, raw, excluded)
    vocab = defaultdict(Counter)
    for key, blocks in raw.items():
        if key[0] in "PH":
            for block in blocks:
                for ln in block: vocab[key[0]].update(ln[1][1:-1])
    out, counts = {}, {}
    for key in sorted(raw):
        c = Counter(); out[key] = [lines_of(key, b, vocab[key[0]], c) for b in raw[key]]; counts[key] = c
    return out, counts


def cell_of(blocks):
    pages = [[ln[0] for ln in b] for b in blocks if b]; bl = [b for b in blocks if b]
    sf = {(p, li) for p, b in enumerate(bl) for li, ln in enumerate(b) if not ln[1]}; sl = {(p, li) for p, b in enumerate(bl) for li, ln in enumerate(b) if not ln[2]}
    return H.Cell(pages, skip_first=sf, skip_last=sl)


def main():
    repo, dl, out, med = sys.argv[1:5]; mode = sys.argv[5] if len(sys.argv) > 5 else "counts"; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    wit, counts = witnesses(Path(med)); hashed = sum(1 for _ in src.manifest(Path(med)).splitlines())
    rows = [["witness", "blocks", "tokens", "lines_first_ok", "lines_last_ok", "hapax_token_share", "E_first", "E_last", "null_sd_first", "null_sd_last", "p_low_first", "p_high_first", "p_low_last", "p_high_last"]]
    for key, blocks in wit.items():
        c = cell_of(blocks)
        if mode == "counts": rows.append([key, len(blocks), c.n, len(c.F), len(c.L), f"{c.share:.3f}"] + [""] * 8); continue
        E = c.E(); nul = c.nulls(H.nrng(f"med:{key}"), H.SHUF)
        rows.append([key, len(blocks), c.n, len(c.F), len(c.L), f"{c.share:.3f}", f"{E[0]:.4f}", f"{E[1]:.4f}", f"{nul[0].std():.4f}", f"{nul[1].std():.4f}",
                     f"{H.p_low(E[0], nul[0]):.4f}", f"{H.p_high(E[0], nul[0]):.4f}", f"{H.p_low(E[1], nul[1]):.4f}", f"{H.p_high(E[1], nul[1]):.4f}"])
        print(",".join(map(str, rows[-1])), flush=True)
    with (out / ("medieval_counts.csv" if mode == "counts" else "medieval.csv")).open("w", newline="") as f: csv.writer(f).writerows(rows)
    for r in rows[:30]: print(",".join(map(str, r)))
    print("hashed files", hashed)


if __name__ == "__main__": main()

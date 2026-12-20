"""Do Voynich lines match known chant melodies (Cantus) under some one-to-one glyph -> note key?

Key-free: a window matches if its repeat pattern (same glyph = same note, different glyph =
different note) occurs in a chant, so the key and transposition don't matter. Glyphs per line with
spaces ignored, benches as one glyph. Rule fixed before running: primary window 12; the Voynich
shows known chant above chance only if its window hit rate beats all 20 word shuffles (words
shuffled within each line), all 20 glyph shuffles (glyphs shuffled within each line) and Macer
(Latin letters). Positive control: 300 chants enciphered with a random key plus 5% copying errors.
Usage: chant_match.py REPO BIBLES WORK DL
"""
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import song_check as sc  # noqa: E402

LENGTHS, PRIMARY, SEEDS = (10, 12, 14), 12, 20


def canon(seq):
    first = {}
    return bytes(first.setdefault(s, len(first)) for s in seq)


def voynich_lines(path):
    out = []
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?\.\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        words = [sc.TOK.findall(w) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m[1], words))
    return out


def chant_melodies(rows):
    out = []
    for r in rows:
        v = r["volpiano"]
        if not v:
            continue
        v = re.sub(r"[^9a-sA-S]|[iI]", "", v.replace("1", "", 1)).lower()
        if len(v) >= PRIMARY:
            out.append((v, r))
    return out


def windows(seqs, L):
    for k, s in enumerate(seqs):
        for i in range(len(s) - L + 1):
            yield k, i, canon(s[i:i + L])


def rate(seqs, table, L):
    n = hit = 0
    for _, _, p in windows(seqs, L):
        n += 1; hit += p in table
    return hit / max(n, 1), n


def extend(vseq, i, L, melody, j):
    """Longest match from (i, j) to the right under one consistent one-to-one key."""
    fwd, back, k = {}, {}, 0
    while i + k < len(vseq) and j + k < len(melody):
        a, b = vseq[i + k], melody[j + k]
        if fwd.setdefault(a, b) != b or back.setdefault(b, a) != a:
            break
        k += 1
    return k, fwd


if __name__ == "__main__":
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    ds.DL = dl
    rows = ds.chants()
    chants = chant_melodies(rows)
    mel = [m for m, _ in chants]
    vlines = voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    vseq = [[g for w in ws for g in w] for _, ws in vlines]
    rng = random.Random(0)
    glyph_sh, word_sh = [], []
    for s in range(SEEDS):
        r = random.Random(s)
        glyph_sh.append([r.sample(x, len(x)) for x in vseq])
        word_sh.append([[g for w in r.sample(ws, len(ws)) for g in w] for _, ws in vlines])
    mac = []
    for row in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]:
        t = re.sub(r"[^a-z]", "", row.split("\t")[-1].lower().replace("v", "u").replace("j", "i"))
        if t:
            mac.append(list(t))
    pos = []
    for m in rng.sample(mel, 300):
        key = dict(zip("9abcdefghjklmnopqrs", rng.sample("ABCDEFGHIJKLMNOPQRS", 19)))
        pos.append([key[c] if rng.random() > 0.05 else rng.choice("ABCDEFGHIJKLMNOPQRS") for c in m])
    print(f"Cantus melodies {len(mel):,}; Voynich paragraph lines {len(vseq):,}; Macer verses {len(mac):,}")
    print("| Window | Chant windows | Voynich hit rate | Word shuffles (max of 20) | Glyph shuffles (max of 20) | Macer | Positive control |\n|---:|---:|---:|---:|---:|---:|---:|")
    first = {}
    for L in LENGTHS:
        table = set()
        for k, i, p in windows(mel, L):
            if L == PRIMARY and p not in first:
                first[p] = (k, i)
            table.add(p)
        v, n = rate(vseq, table, L)
        ws = [rate(x, table, L)[0] for x in word_sh]
        gsh = [rate(x, table, L)[0] for x in glyph_sh]
        mc, pc = rate(mac, table, L)[0], rate(pos, table, L)[0]
        print(f"| {L} | {len(table):,} patterns | {v:.2%} ({n:,} windows) | {max(ws):.2%} (mean {sum(ws) / SEEDS:.2%}) | "
              f"{max(gsh):.2%} (mean {sum(gsh) / SEEDS:.2%}) | {mc:.2%} | {pc:.0%} |", flush=True)
        if L == PRIMARY:
            verdict = v > max(ws) and v > max(gsh) and v > mc
            print(f"verdict at {PRIMARY}: {'above chance' if verdict else 'no sign of known chant above chance'}")
        del table
    best = []
    for (locus, _), s in zip(vlines, vseq):
        for i in range(len(s) - PRIMARY + 1):
            p = canon(s[i:i + PRIMARY])
            if p in first:
                k, j = first[p]
                n, key = extend(s, i, PRIMARY, mel[k], j)
                best.append((n, locus, i, k, j, key))
    best.sort(key=lambda x: -x[0])
    longest_null = 0
    for x in word_sh[0]:
        for i in range(len(x) - PRIMARY + 1):
            p = canon(x[i:i + PRIMARY])
            if p in first:
                k, j = first[p]; longest_null = max(longest_null, extend(x, i, PRIMARY, mel[k], j)[0])
    longest_mac = 0
    for x in mac:
        for i in range(len(x) - PRIMARY + 1):
            p = canon(x[i:i + PRIMARY])
            if p in first:
                k, j = first[p]; longest_mac = max(longest_mac, extend(x, i, PRIMARY, mel[k], j)[0])
    print(f"\nLongest match found: Voynich {best[0][0] if best else 0} glyphs; word-shuffled Voynich {longest_null}; Macer {longest_mac}")
    print("| Voynich line | Glyphs matched | Chant (incipit) | Genre | Source, folio |\n|---|---|---|---|---|")
    seen = set()
    for n, locus, i, k, j, key in best:
        if locus in seen:
            continue
        seen.add(locus)
        r = chants[k][1]
        g = "".join(f"{x}" if len(x) == 1 else f"[{x}]" for x in vseq[[l for l, _ in vlines].index(locus)][i:i + n])
        inc = " ".join(r["full_text"].split()[:5])
        print(f"| {locus} | {n}: `{g}` | {inc} | {r['genre_id']} | {r['source_id']}, {r['folio']} |")
        if len(seen) == 8:
            break

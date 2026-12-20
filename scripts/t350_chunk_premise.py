"""T350 premise check: can a cipher where each common glyph group ("chunk") stands for one plaintext letter produce text that looks
like the Voynich? Chunks are learned from Voynich B by pair merges (BPE) inside words. A control enciphers a Bible text letter by
letter, picking one of the letter's chunks by its Voynich count, either anywhere ("free") or among chunks seen at that position in a
word ("positional"), and groups chunks into words with the Voynich's own chunks-per-word sequence. The control is then compared with
held-out Voynich B: share of word tokens that are attested Voynich word types, glyph conditional entropy h2, types, top-10 share.
Usage: t350_chunk_premise.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

T = C.T
MERGES, LANGS, MODES, SEED = (None, 10, 40, 100), ("Latin", "Italian", "German"), ("free", "positional"), 350


def bpe(words, n):
    """Learn n merges on word glyph tuples weighted by count; return the merge list."""
    vocab = collections.Counter(tuple((g,) for g in w) for w in words); merges = []
    for _ in range(n):
        pc = collections.Counter()
        for w, c in vocab.items():
            for a, b in zip(w, w[1:]): pc[(a, b)] += c
        if not pc: break
        (a, b), _ = max(pc.items(), key=lambda kv: (kv[1], kv[0])); merges.append((a, b)); nv = collections.Counter()
        for w, c in vocab.items(): nv[merge_one(w, a, b)] += c
        vocab = nv
    return merges


def merge_one(w, a, b):
    out, i = [], 0
    while i < len(w):
        if i + 1 < len(w) and w[i] == a and w[i + 1] == b: out.append(a + b); i += 2
        else: out.append(w[i]); i += 1
    return tuple(out)


def segment(w, merges):
    s = tuple((g,) for g in w)
    for a, b in merges: s = merge_one(s, a, b)
    return s


def h2(words):
    """Conditional entropy of a glyph given the previous one, word boundaries as a symbol."""
    bi, un = collections.Counter(), collections.Counter()
    for w in words:
        s = ("#",) + tuple(w) + ("#",)
        for a, b in zip(s, s[1:]): bi[(a, b)] += 1; un[a] += 1
    n = sum(bi.values())
    return -sum(c / n * math.log2(c / un[a]) for (a, b), c in bi.items())


def profile(words, vocab):
    c = collections.Counter(words); n = len(words)
    return dict(invocab=sum(v for w, v in c.items() if w in vocab) / n, h2=h2(words), types=len(c) * 10000 / n,
                top10=sum(v for _, v in c.most_common(10)) / n)


def control(lang, segs, plain, mode, rnd, A, ix, fq):
    """segs: Voynich B words as chunk tuples (in order). Returns the control's words as glyph tuples."""
    cc = collections.Counter(ch for s in segs for ch in s); chunks = sorted(cc); rnd.shuffle(chunks); key = {}
    for c, ch in zip(range(A), chunks): key[ch] = c
    for ch in chunks[A:]: key[ch] = rnd.choices(range(A), fq)[0]
    by = collections.defaultdict(list)
    for ch, c in key.items(): by[c].append(ch)
    pos = collections.defaultdict(collections.Counter)
    for s in segs:
        for k, ch in enumerate(s): pos[(min(k, 3), k == len(s) - 1)][ch] += 1
    out, i = [], 0
    for s in segs:
        if i + len(s) > len(plain): break
        w = []
        for k in range(len(s)):
            hs = by[ix[plain[i]]]; i += 1
            wts = [pos[(min(k, 3), k == len(s) - 1)][h] for h in hs] if mode == "positional" else [cc[h] for h in hs]
            if not any(wts): wts = [cc[h] for h in hs]
            w += list(rnd.choices(hs, wts)[0])
        out.append(tuple(w))
    return out


if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    mx.setup(str(repo), str(dl)); rnd = random.Random(SEED)
    P = T.build(T.zl_lines(repo), "B", T.headers(repo)); pages = collections.defaultdict(list)
    for p in P: pages[p["page"]] += [tuple(w) for l in p["lines"] for w in l]
    keys = sorted(pages); rnd.shuffle(keys); half = set(keys[: len(keys) // 2])
    w1 = [w for k in keys if k in half for w in pages[k]]; w2 = [w for k in keys if k not in half for w in pages[k]]; allw = w1 + w2
    vocab1 = set(w1); ref = profile(w2, vocab1)
    md = [f"## T350: glyph-chunk cipher premise check (Voynich B)\n",
          f"Held-out reference: Voynich B pages split at random into halves ({len(w1):,} / {len(w2):,} words). In-vocabulary = share of word tokens "
          "whose type occurs in the first half. Controls are compared with the same first half. Types per 10,000 tokens.\n",
          "| Text | Merges | Chunk types | Mode | In-vocabulary | h2 (bits) | Types / 10k | Top-10 share |", "|---|---:|---:|---|---:|---:|---:|---:|",
          f"| Voynich B, second half | | | | {ref['invocab']:.3f} | {ref['h2']:.2f} | {ref['types']:.0f} | {ref['top10']:.3f} |"]
    rows = []
    for m in MERGES:
        segs = [(w,) for w in allw] if m is None else [segment(w, merges) for merges in [bpe(allw, m)] for w in allw]; nch = len({c for s in segs for c in s})
        for lang in LANGS:
            lm = LM(bible_letters(bib, lang, "tail")); plain = bible_letters(bib, lang, "head"); ix = {c: i for i, c in enumerate(lm.al)}
            for mode in MODES:
                cw = control(lang, segs, plain, mode, rnd, lm.A, ix, lm.freq)[: len(w2)]
                pr = profile(cw, vocab1); rows.append((m, lang, mode, pr))
                md.append(f"| {lang} control | {m or 'word'} | {nch} | {mode} | {pr['invocab']:.3f} | {pr['h2']:.2f} | {pr['types']:.0f} | {pr['top10']:.3f} |")
                print(m, lang, mode, pr, file=sys.stderr, flush=True)
    pos_ok = all(r[3]["invocab"] >= .8 * ref["invocab"] and abs(r[3]["h2"] - ref["h2"]) <= .15 for r in rows if r[0] is None)
    rows = [r for r in rows if r[0] is not None]
    close = [r for r in rows if r[3]["invocab"] >= .8 * ref["invocab"] and abs(r[3]["h2"] - ref["h2"]) <= .15]
    far = all(r[3]["invocab"] < .5 * ref["invocab"] for r in rows)
    verdict = "control-failed: whole-word chunks do not reproduce the reference" if not pos_ok else ("supported: some chunk cipher reproduces the Voynich's word forms and glyph order" if close else
               "refuted: no chunk cipher setting comes near the Voynich's word forms or glyph order" if far else "undecided")
    md += ["", f"- Positive control (merges 'word': each whole Voynich word is one chunk, the T347 design) within the 'close' bounds in every row: {'pass' if pos_ok else 'FAIL'}.",
           f"- Rule: supported if a setting reaches >= 0.8 of the reference in-vocabulary share and h2 within 0.15 bits; refuted if every setting is "
           f"under 0.5 of it (h2 not needed: chunks are cut from Voynich text, so their glyph pairs look Voynich-like by construction); else undecided. Settings close: {len(close)} of {len(rows)}.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))

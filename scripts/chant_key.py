"""Find the glyph -> note key that makes the most chant-like 3-note combinations.

Target: interpolated trigram model of Cantus melodies (19 pitches), 600 chants held out.
Key: each glyph type -> one pitch (several glyphs may share a pitch). Score per note:
mean log P(note | two before) - LAMBDA * KL(decoded note frequencies || chant note frequencies);
the penalty stops the trivial key that maps everything to one reciting note.
Search: hill climbing over single-glyph changes, 1 frequency-rank start + 12 random starts.
Rule fixed before running:
- positive control (stage "control"): held-out chants under a random key, the 6 commonest pitches
  written with 2 glyphs each; must decode >= 80% of notes correctly, else stop.
- verdict (stage "test"): the Voynich (Currier B lines) fits chant only if its best score beats
  both Macer (Latin letters) and Voynich B with glyphs shuffled within lines.
Usage: chant_key.py REPO BIBLES WORK DL control|test
"""
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm  # noqa: E402
import datatypes_screen as ds  # noqa: E402

PITCH = "9abcdefghjklmnopqrs"
LAMBDA, STARTS = 1.0, 12


def model(melodies):
    P = len(PITCH); idx = {c: i for i, c in enumerate(PITCH)}
    c1 = np.zeros(P); c2 = np.zeros((P, P)); c3 = np.zeros((P, P, P))
    for m in melodies:
        x = [idx[c] for c in m]
        for i, a in enumerate(x):
            c1[a] += 1
            if i >= 1: c2[x[i - 1], a] += 1
            if i >= 2: c3[x[i - 2], x[i - 1], a] += 1
    p1 = (c1 + 0.5) / (c1 + 0.5).sum()
    p2 = (c2 + 0.1) / (c2 + 0.1).sum(1, keepdims=True)
    p3 = (c3 + 0.01) / (c3 + 0.01).sum(2, keepdims=True)
    L = np.log(0.8 * p3 + 0.15 * p2[None, :, :] + 0.05 * p1[None, None, :])
    return L, p1


class Problem:
    def __init__(self, lines, L, u):
        syms = sorted({s for l in lines for s in l}, key=str)
        self.syms = syms; ids = {s: i for i, s in enumerate(syms)}
        tri = Counter(); uni = Counter()
        for l in lines:
            x = [ids[s] for s in l]
            uni.update(x)
            tri.update(zip(x, x[1:], x[2:]))
        k = np.array(list(tri.keys())); self.a, self.b, self.c = k[:, 0], k[:, 1], k[:, 2]
        self.n = np.array(list(tri.values()), float); self.N = self.n.sum()
        self.uni = np.array([uni[i] for i in range(len(syms))], float)
        self.L, self.u = L, u

    def score(self, f):
        fit = (self.n * self.L[f[self.a], f[self.b], f[self.c]]).sum() / self.N
        q = np.bincount(f, weights=self.uni, minlength=len(PITCH)) / self.uni.sum()
        kl = (q[q > 0] * np.log(q[q > 0] / self.u[q > 0])).sum()
        return fit - LAMBDA * kl, fit

    def climb(self, f):
        best = self.score(f)[0]; improved = True
        while improved:
            improved = False
            for s in range(len(f)):
                for p in range(len(PITCH)):
                    if p == f[s]: continue
                    old = f[s]; f[s] = p; sc = self.score(f)[0]
                    if sc > best + 1e-12: best, improved = sc, True
                    else: f[s] = old
        return best, f

    def solve(self, seed=0):
        r = random.Random(seed)
        rank = np.argsort(-self.uni); f0 = np.zeros(len(self.syms), int)
        order = np.argsort(-self.u)
        for k, s in enumerate(rank): f0[s] = order[min(k, len(order) - 1)]
        starts = [f0] + [np.array([r.randrange(len(PITCH)) for _ in self.syms]) for _ in range(STARTS)]
        results = sorted((self.climb(s.copy()) for s in starts), key=lambda x: -x[0])
        best, f = results[0]
        return best, self.score(f)[1], f, [x[0] for x in results]


def enciphered(melodies, seed=0):
    r = random.Random(seed)
    common = [c for c, _ in Counter(c for m in melodies for c in m).most_common(6)]
    key, n = {}, 0
    for c in PITCH:
        key[c] = [f"s{n}"] + ([f"s{n + 1}"] if c in common else []); n += len(key[c])
    return [[r.choice(key[c]) for c in m] for m in melodies]


if __name__ == "__main__":
    repo, stage = Path(sys.argv[1]), sys.argv[5]
    ds.DL = Path(sys.argv[4])
    mel = [m for m, _ in cm.chant_melodies(ds.chants())]
    r = random.Random(0); held = set(r.sample(range(len(mel)), 600))
    L, u = model([m for i, m in enumerate(mel) if i not in held])
    test = [mel[i] for i in sorted(held)]
    true = Problem([list(m) for m in test], L, u)
    ident = np.array([PITCH.index(s) for s in true.syms])
    print(f"real held-out chant, true notes: score {true.score(ident)[0]:.3f}, trigram fit {true.score(ident)[1]:.3f} nats/note")
    if stage == "control":
        cipher = enciphered(test)
        pr = Problem(cipher, L, u)
        best, fit, f, all_ = pr.solve()
        plain = [c for m in test for c in m]; flat = [s for l in cipher for s in l]
        dec = [PITCH[f[pr.syms.index(s)]] for s in flat]
        acc = sum(a == b for a, b in zip(plain, dec)) / len(plain)
        print(f"positive control: {len(pr.syms)} cipher symbols, {len(plain):,} notes; best score {best:.3f}, "
              f"fit {fit:.3f}; notes decoded correctly {acc:.0%} -> {'PASS' if acc >= 0.8 else 'FAIL'}")
        print("restart scores: " + " ".join(f"{x:.3f}" for x in all_))
    if stage == "test":
        import re
        fin = Counter(m[-1] for m in mel)
        print("commonest chant finals: " + " ".join(f"{c}:{v / len(mel):.0%}" for c, v in fin.most_common(5)))
        lang = {}
        for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if h: lang[h[1]] = h[2]
        vl = [(loc, ws) for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt") if lang.get(loc.split(".")[0]) == "B"]
        vseq = [[g for w in ws for g in w] for _, ws in vl]
        mac = []
        for row in open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]:
            t = re.sub(r"[^a-z]", "", row.split("\t")[-1].lower().replace("v", "u").replace("j", "i"))
            if t: mac.append(list(t))
        runs = [("Voynich B (lines, spaces ignored)", vseq), ("Macer, Latin letters", mac)]
        runs += [(f"Voynich B, glyphs shuffled in line (seed {s})", [random.Random(s).sample(x, len(x)) for x in vseq]) for s in range(3)]
        print("| Text | Symbols | Glyphs | Best score | Trigram fit (nats/note) | Runner-up start |\n|---|---:|---:|---:|---:|---:|")
        out = {}
        for name, lines in runs:
            pr = Problem(lines, L, u); best, fit, f, all_ = pr.solve()
            out[name] = (best, pr, f)
            print(f"| {name} | {len(pr.syms)} | {int(pr.uni.sum()):,} | {best:.3f} | {fit:.3f} | {all_[1]:.3f} |", flush=True)
        v = out["Voynich B (lines, spaces ignored)"][0]
        nulls = [b for k, (b, _, _) in out.items() if not k.startswith("Voynich B (")]
        print(f"verdict: {'fits chant better than the controls' if v > max(nulls) else 'no better than the controls'} "
              f"(Voynich {v:.3f} vs best control {max(nulls):.3f}; real chant {true.score(ident)[0]:.3f})")
        _, pr, f = out["Voynich B (lines, spaces ignored)"]
        key = {s: PITCH[f[i]] for i, s in enumerate(pr.syms)}
        names = "GABCDEF"
        print("key (glyph -> Volpiano pitch, note name if 9 = low G): " +
              ", ".join(f"{s}={key[s]}({names[PITCH.index(key[s]) % 7]})" for s in sorted(key, key=lambda s: -pr.uni[pr.syms.index(s)])))
        import json
        json.dump(key, open(Path(sys.argv[3]) / "chant_key_best.json", "w"))

"""T1820: the window's lexicons and lexicon-share scorer. Plan: results/t1820/plan.md.

A Scorer segments a reading's letters with an order-5 character model that never sees the lexicon, then gives the share
of its tokens of 3 or more letters that the lexicon holds.

    scorer = scorer_for(model, bibles, dl)          # model: one of t1820_text.MODELS
    got = scorer.share(letters)                     # letters: a reading's whole stream, as a solver report gives it

Usage: t1820_score.py build BIBLES DL OUT           write each model's lexicon under OUT (Bible words: keep them out of git)
       t1820_score.py share MODEL BIBLES DL FILE    score a file of letters"""
import collections, functools, hashlib, json, math, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1820_text as X  # noqa: E402

ORDER, BETA, LONG = 5, 2.0, 3


class Scorer:
    def __init__(self, words):
        self.lexicon = frozenset(words)
        text = " ".join(words)
        self.counts = [collections.Counter(text[i:i + k] for i in range(len(text) - k + 1)) for k in range(1, ORDER + 1)]
        self.totals = [collections.Counter() for _ in range(ORDER)]
        for counts, totals in zip(self.counts, self.totals):
            for gram, n in counts.items():
                totals[gram[:-1]] += n
        self.base = len(text) + len(self.counts[0])
        self.lp = functools.lru_cache(maxsize=None)(self._lp)

    def _lp(self, context, z):
        p = (self.counts[0][z] + 1) / self.base
        for k in range(1, len(context) + 1):
            head = context[-k:]
            p = (self.counts[k][head + z] + BETA * p) / (self.totals[k][head] + BETA)
        return math.log(p)

    def segment(self, letters):
        """The stream's most probable words under the character model."""
        keep = ORDER - 1
        states = {" ": (0.0, None)}  # the last letters and spaces -> (log-probability, backpointer)
        for i, z in enumerate(letters):
            new = {}
            for state, (value, back) in states.items():
                moves = [(value + self.lp(state, z), (state + z)[-keep:], False)]
                if i:
                    spaced = (state + " ")[-keep:]
                    moves.append((value + self.lp(state, " ") + self.lp(spaced, z), (spaced + z)[-keep:], True))
                for score, nxt, cut in moves:
                    if nxt not in new or score > new[nxt][0]:
                        new[nxt] = (score, (back, cut))
            states = new
        state = max(states, key=lambda s: states[s][0] + self.lp(s, " "))
        back, cuts = states[state][1], []
        while back:
            back, cut = back
            cuts.append(cut)
        words = []
        for z, cut in zip(letters, reversed(cuts)):
            if cut or not words:
                words.append("")
            words[-1] += z
        return words

    def share(self, letters):
        long = [w for w in self.segment(letters) if len(w) >= LONG]
        hits = sum(w in self.lexicon for w in long)
        return dict(share=hits / len(long) if long else 0.0, hits=hits, tokens=len(long))


def scorer_for(model, bibles, dl):
    return Scorer(X.vocabulary(bibles, dl, model))


def build(bibles, dl, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for model in X.MODELS:
        words = sorted(set(X.vocabulary(bibles, dl, model)))
        data = "".join(w + "\n" for w in words).encode()
        (out / f"{model}.txt").write_bytes(data)
        print(f"{hashlib.sha256(data).hexdigest()}  {model}  {len(words)} words", flush=True)


if __name__ == "__main__":
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == "build":
        build(*args)
    elif mode == "share":
        model, bibles, dl, path = args
        print(json.dumps(scorer_for(model, bibles, dl).share("".join(Path(path).read_text(encoding="utf-8").split()))))
    else:
        sys.exit(__doc__)

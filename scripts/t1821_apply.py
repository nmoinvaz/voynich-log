"""T1821 part A: read new text with a finished gibbs_t1801 run's units and key. Plan: results/t1821/apply/plan.md.

A run is its fit words, its training text and the binary's state file. The state file holds the word-type splits and the key
by unit number, not the unit labels; the labels are rebuilt from the fit words, which t1801_run.problem numbers by first
appearance. The key is never changed by the new text.

Usage (from the worktree root; DL is ~/Source/voynich-log/dl):
  t1821_apply.py --state STATE --fit TEXT --new TEXT --repo REPO --bibles BIBLES --dl DL --out DIR [--gibbs BIN] [--verify]
TEXT: one line per text line, glyph words separated by one space. --gibbs rescores the rebuilt state through the binary and
checks its joint equals the state's. --verify (needs --new equal to --fit) requires the reading to equal the state's letters.
Nothing printed holds cipher text."""
import argparse, collections, json, math, re, sys, types
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
import t1801_run as G  # noqa: E402
sys.argv = argv

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def glyph_word(text):
    """A written word as glyph tuples, or None when it holds anything but glyphs."""
    g = tuple(GLYPH.findall(text))
    return g if "".join(g) == text else None


def load_state(path):
    said = dict(line.split(" ", 1) for line in Path(path).read_text().splitlines())
    return dict(joint=float(said["joint"]), choice=[int(x) for x in said["choice"].split()],
                key=[int(x) for x in said["key"].split()], letters=said["letters"])


class Run:
    """A fitted run's units and key, rebuilt from its fit glyph-word tuples (readable words only, in order)."""

    def __init__(self, fit_words, train, state, q=G.Q_TWO):
        ctx = types.SimpleNamespace(alphabet="".join(sorted(set(train))), train=train)
        glyphs = len({g for w in fit_words for g in w})
        self.prob = G.problem(ctx, fit_words, G.L.options, lambda u: u[0], G.glyph_count, glyphs, q, None, None)
        self.state, p = state, self.prob
        if len(state["key"]) != len(p["units"]) or len(state["choice"]) != len(p["types"]):
            raise ValueError(f"state holds {len(state['key'])} keys and {len(state['choice'])} word types; "
                             f"the fit words give {len(p['units'])} and {len(p['types'])}")
        self.alphabet, labels = p["alphabet"], p["labels"]
        self.letter = {labels[u]: self.alphabet[c] for u, c in enumerate(state["key"]) if c >= 0}
        self.index = {labels[u]: c for u, c in enumerate(state["key"]) if c >= 0}
        types_of = {}
        for w, t in zip(fit_words, p["words"]):
            types_of.setdefault(w, t)
        self.fit_split = {w: tuple(labels[u] for u in p["types"][t][state["choice"][t]]) for w, t in types_of.items()}
        self.count = collections.Counter(u for t in p["words"] for u in p["types"][t][state["choice"][t]])
        self.total = sum(self.count.values())
        self.count = {labels[u]: n for u, n in self.count.items()}

    def usable(self, split):
        return all(u in self.letter for u in split)

    def by_rule(self, word):
        """The split the rule picks with no fit-word shortcut: the usable split of highest summed log relative unit count."""
        best, best_score = None, -math.inf
        for split in G.L.options(word):
            if not self.usable(split): continue
            s = sum(math.log(self.count.get(u, 0.5) / self.total) for u in split)
            if s > best_score: best, best_score = split, s
        return best

    def split(self, word):
        """(units, seen): a word type met in the fit keeps its fit split; others take the rule's; None when none is usable."""
        if word in self.fit_split: return self.fit_split[word], True
        return self.by_rule(word), False

    def read(self, words):
        """Per word: its units, how many words were read, and the readings [[glyphs, letter] per unit]. A word that is not
        glyphs, or has no usable split, stays whole with blank letters."""
        units, readings, seen = [], [], []
        for w in words:
            split, was = self.split(w) if w is not None else (None, False)
            seen.append(was)
            if split is None:
                units.append((("W", "".join(w or ())),))
                readings.append([["".join(w or ()), ""]])
            else:
                units.append(split)
                readings.append([[u[1], self.letter[u]] for u in split])
        return units, readings, seen

    def rescore(self, gibbs):
        """The binary's joint for the rebuilt problem and the state; equals the state's when the units are the run's."""
        G.BIN = Path(gibbs).resolve()
        return G.binary("score", G.text(self.prob, 0, 1, 0, 0, 0, self.state))

    def export(self):
        """The run's units and key as one record: each used unit's label, letter and fit count, and each fit word's split."""
        return dict(alphabet=self.alphabet, units=[[u[0], u[1], self.letter[u], self.count.get(u, 0)] for u in self.letter],
                    splits=[[("".join(w)), [list(u) for u in s]] for w, s in self.fit_split.items()])


def letters_of(readings):
    return "".join(c for w in readings for _, c in w)


def read_text(path):
    return [[glyph_word(w) for w in line.split(" ")] for line in Path(path).read_text().splitlines()]


def score(run, units, tw, truth):
    """T587's letter count through t610_solve.score: the read words against the true unit words and letters."""
    key = dict(run.index)
    seq = [0 if all(u in key for u in w) else -1 for w in units for _ in w]
    lm = collections.namedtuple("Alphabet", "al")(run.alphabet)
    return G.P.score(units, tw, truth, key, seq, lm)


def main(args=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", type=Path, required=True)
    ap.add_argument("--fit", type=Path, required=True)
    ap.add_argument("--new", type=Path, required=True)
    for k in ("--repo", "--bibles", "--dl", "--out"):
        ap.add_argument(k, required=True, type=Path)
    ap.add_argument("--gibbs", type=Path)
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(args)
    G.mx.setup(str(a.repo.resolve()), str(a.dl.resolve()))
    train = G.L.bible_letters(a.bibles.resolve(), "Latin", "tail")
    fit = [w for ln in read_text(a.fit) for w in ln if w is not None]
    run = Run(fit, train, load_state(a.state))
    if a.gibbs:
        again = run.rescore(a.gibbs)["joint"]
        if abs(again - run.state["joint"]) > 1e-9 * abs(run.state["joint"]):
            raise SystemExit(f"rescored joint {again} differs from the state's {run.state['joint']}")
    lines = read_text(a.new)
    flat = [w for ln in lines for w in ln]
    units, readings, seen = run.read(flat)
    out, at = [], 0
    for ln in lines:
        out.append(readings[at:at + len(ln)])
        at += len(ln)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "reading.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
    (a.out / "letters.txt").write_text(letters_of(readings) + "\n")
    blank = sum(all(c == "" for _, c in r) for r in readings)
    print(json.dumps(dict(words=len(flat), seen=sum(seen), blank=blank, letters=len(letters_of(readings)))))
    if a.verify:
        same = a.new.read_bytes() == a.fit.read_bytes() and letters_of(readings) == run.state["letters"]
        print(json.dumps(dict(verify=same)))
        return 0 if same else 3
    return 0


if __name__ == "__main__":
    sys.exit(main())

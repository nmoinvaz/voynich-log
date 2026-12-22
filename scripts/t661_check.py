"""Compare direct windows with the published pair and run tables."""
from collections import Counter
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t661_load import ROOT, load
from t661_mass import conditioned, exact
from t661_sampler import Sampler

REFERENCE = {
    "ZL3b": (94, 114, 130, 119, 75, 63, 52),
    "IT2a": (90, 110, 134, 123, 76, 62, 53),
    "GC2a": (93, 107, 128, 115, 74, 62, 50),
}


def synthetic():
    rng = Random(661)
    for _ in range(500):
        p = "".join(rng.choices("yoqdCHs", k=rng.randrange(3, 12)))
        sample = Sampler(p, limit=100000)
        if Counter(v[0] for v in sample.values) != exact(p):
            raise ValueError("mass mismatch")
        for target in exact(p):
            conditioned(Sampler(p, limit=0), target, rng)
    print("500 synthetic paragraphs matched")


def check(data):
    rows = (ROOT / "tables.md").read_text().split("## Run counts")[1].splitlines()
    reported = {}
    for line in rows:
        cols = [v.strip() for v in line.split("|")[1:-1]]
        if cols and cols[0] in REFERENCE:
            reported[cols[0]] = int(cols[1]), int(cols[5])
    if set(data) != set(REFERENCE) or set(reported) != set(data):
        raise ValueError("missing reading")
    for name, paragraphs in data.items():
        wins = Counter(p[i:i+n] for p in paragraphs for n in (2, 3, 4) for i in range(len(p)-n+1))
        if "--mutate=reference" in sys.argv:
            wins["yo"] += 1
        if tuple(wins[k] for k in "yo yd oq dq sq qC qH".split()) != REFERENCE[name]:
            raise ValueError("pair counts differ from T658")
        triples = sum(wins[k] for k in "yoq ydq oqC oqH dqC dqH sqC sqH".split())
        quads = sum(wins[k] for k in "yoqC yoqH ydqC ydqH".split())
        if (triples, quads) != reported[name]:
            raise ValueError("run counts differ from direct windows")
        print(name, "all seven pairs matched,", triples, "triples,", quads, "quadruples")


if __name__ == "__main__":
    synthetic()
    check(load(Path(sys.argv[1]), Path(sys.argv[4])))

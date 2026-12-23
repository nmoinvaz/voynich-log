"""T1523 step 2: pick the loader from T395's token counts and coverage. No page statistic here."""
import itertools

import t1523_load as L

# T395 report: conforming tokens, coverage %
TARGET = {("ZL", "A"): (10346, "92.4"), ("ZL", "B"): (22020, "95.8"),
          ("IT", "A"): (10232, "92.3"), ("IT", "B"): (21853, "95.9")}
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}


def counts(pages, lang):
    words = [w for lg, _, ws in pages if lg == lang for w in ws]
    good = sum(L.slots(w) is not None for w in words)
    return len(words), good, f"{100 * good / len(words):.1f}"


def main():
    names = list(L.SWITCHES)
    for n in range(len(names) + 1):
        for flip in itertools.combinations(names, n):
            opt = dict(L.DEFAULT, **{k: L.SWITCHES[k] for k in flip})
            got = {}
            for source, name in FILES.items():
                pages = L.voynich(name, opt)
                for lang in "AB":
                    got[source, lang] = counts(pages, lang)
            hits = sum(got[k][1:] == TARGET[k] for k in TARGET)
            off = sum(abs(got[k][1] - TARGET[k][0]) for k in TARGET)
            yield off, -hits, n, "+".join(flip) or "plan", got


if __name__ == "__main__":
    rows = sorted(main(), key=lambda r: r[:4])
    print("loader\tcells_exact\toff\t" + "\t".join(f"{s}_{l}" for s, l in TARGET))
    for off, hits, _, label, got in rows[:12] + [r for r in rows if r[3] == "plan"]:
        cells = "\t".join(f"{got[k][1]}/{got[k][0]}={got[k][2]}" for k in TARGET)
        print(f"{label}\t{-hits}\t{off}\t{cells}")
    words = [w for _, _, ws in L.timm() for w in ws]
    good = sum(L.slots(w) is not None for w in words)
    print(f"timm\ttokens {len(words)}\tconforming {good} (T395 10438)\tcoverage {100 * good / len(words):.1f} (96.4)\t"
          f"pages {len(L.timm())}")

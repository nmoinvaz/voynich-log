"""Compare registered column ordinals with each interlinear witness separately."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t948_gate import EDITIONS, PAGES, compare, decision, gate, index, kind, old, require, save

CATEGORIES = "plain high ambiguous unreadable missing multi other".split()


def score():
    sample, files = gate(verify=True)
    summary, positions, extras = [], [], []
    primary, exceptions = [], []
    for edition in EDITIONS:
        for code, records in old.witnesses(files[edition]):
            lookup = index(records)
            extra = lookup.keys() - sample.keys()
            for p, i in sorted(extra):
                extras.append((edition, code, p, i, len(lookup[p, i]), kind(lookup[p, i])))
            pooled = Counter()
            for page in PAGES:
                counts = Counter()
                for (p, i), (label, line, sign) in sorted(sample.items()):
                    if p != page:
                        continue
                    values = lookup.get((p, i), [])
                    modern, early, usable, agree, literal, exact = compare(sign, values)
                    positions.append((edition, code, p, i, label, line, modern, early, len(values),
                                      usable, agree, literal, exact))
                    if (edition, code) == ("E6", "F") and not agree:
                        new = sign if modern == "plain" else modern
                        prev = values[0] if early == "plain" or values == ["*"] else early
                        exceptions.append((p, i, label, line, new, prev, "disagree" if usable else "excluded"))
                    counts[early] += 1
                    counts["zl_plain"] += modern == "plain"
                    counts["comparable"] += usable
                    counts["agree"] += agree
                    counts["literal"] += literal
                    counts["exact"] += exact
                    counts["records"] += len(values)
                counts["extras"] = sum(len(lookup[k]) for k in extra if k[0] == page)
                require(sum(counts[c] for c in CATEGORIES) == PAGES[page], "page inventory")
                pooled.update(counts)
                summary.append(summary_row(edition, code, page, counts))
                if (edition, code) == ("E6", "F"):
                    primary.append((counts["zl_plain"], counts["comparable"], counts["agree"]))
            require(pooled["records"]+pooled["extras"] == sum(map(len, lookup.values())), "records")
            summary.append(summary_row(edition, code, "both", pooled))
    require(len(primary) == 2, "deciding witness")
    n, m, hits = map(sum, zip(*primary))
    verdict = decision(primary)
    save("positions", "edition code page ordinal label_locus P_locus modern early records comparable "
         "agree literal_eligible literal_equal", positions)
    save("exceptions", "page ordinal label_locus P_locus ZL3b E6_F status", exceptions)
    save("extras", "edition code page ordinal records category", extras)
    save("summary", "edition code page zl_plain comparable agree coverage agreement literal_eligible "
         "literal_equal records extra_records " + " ".join(CATEGORIES), summary)
    save("call", "edition code zl_plain comparable agree decision", [("E6", "F", n, m, hits, verdict)])
    print("E6 F", primary, verdict)


def summary_row(edition, code, page, counts):
    n, m, hits = (counts[k] for k in ("zl_plain", "comparable", "agree"))
    return (edition, code, page, n, m, hits, f"{m/n:.6f}", f"{hits/m:.6f}" if m else "",
            counts["literal"], counts["exact"], counts["records"], counts["extras"],
            *(counts[k] for k in CATEGORIES))


if __name__ == "__main__":
    score()

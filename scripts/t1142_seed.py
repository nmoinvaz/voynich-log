"""T1142, after the blind pass: what the 4-decimal gap and the dropped words amount to.

usage: t1142_seed.py DATA_DIR OUT_CSV

replay: T430's seed 430, whose first draws are the ZL and then the IT2a permutations.
reseed: share of 40 reseeded 50-permutation runs whose excess prints as T430's.
cut: T430's parse, but a dropped word ends the pair instead of joining its neighbors.
"""
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1142_recount as R  # noqa: E402

PRINTED = {"ZL": "0.1384", "IT2a": "0.1279"}
IDENTITY = (list(range(len(R.EXIT))), list(range(len(R.ENTRY))))


def measure(data, rng):
    observed = data.table(data.right)
    excess = R.Excess([observed] + [data.permuted(rng) for _ in range(R.PERMS)], data.n)
    glyph = excess(*IDENTITY)
    shares = [excess(*R.class_maps(part)) / glyph for part in R.PARTITION_SETS.values()]
    return glyph, shares


def main():
    R.lower_priority()
    data_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    opt = dict(R.DEFAULTS, **R.REVIEWED)
    rows = ["check,transcription,pairs,excess,pen_S,stolfi_S,share_printing_as_T430"]
    replay = random.Random(430)
    for name, filename in R.TRANSCRIPTIONS:
        data = R.Data(R.parse(data_dir / filename, opt))
        glyph, (pen, stolfi) = measure(data, replay)
        rows.append(f"replay,{name},{data.n},{glyph:.4f},{pen:.3f},{stolfi:.3f},")
        values = [measure(data, random.Random(f"t1142:{name}:{r}"))[0] for r in range(40)]
        share = sum(f"{v:.4f}" == PRINTED[name] for v in values) / len(values)
        rows.append(f"reseed,{name},{data.n},{statistics.fmean(values):.5f},,,{share:.3f}")
        cut = R.Data(R.parse(data_dir / filename, dict(opt, words="cut")))
        runs = [measure(cut, random.Random(f"t1142:{name}:{r}")) for r in range(10)]
        mean = statistics.fmean
        rows.append(f"cut,{name},{cut.n},{mean(g for g, _ in runs):.5f},"
                    f"{mean(s[0] for _, s in runs):.4f},{mean(s[1] for _, s in runs):.4f},")
    out.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()

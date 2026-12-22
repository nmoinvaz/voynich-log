"""T820: write a job file and the plant seeds. Usage: t820_jobs.py STAGE   (1: rate 0 wrapped and bare; 2: planted rates, needs eligible.json)
Plant seeds come from Random(820), one draw per (generator, section, rate, seed) in sorted order; written to results/t820/seeds.csv."""
import json, random, sys
from pathlib import Path
RES = Path(__file__).resolve().parent.parent / "results/t820"
GENS, SECTIONS, SEEDS = ("g1", "g2", "g3"), "AB", range(980, 985)
RATES = (0, 2, 5, 10, 15, 20, 30)


def plant_seeds():
    rnd, out = random.Random(820), {}
    for g in GENS:
        for L in SECTIONS:
            for r in RATES:
                for s in SEEDS: out[g, L, r, s] = rnd.getrandbits(31)
    return out


if __name__ == "__main__":
    ps, stage = plant_seeds(), sys.argv[1]
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "seeds.csv").write_text("generator,section,rate_pct,seed,plant_seed\n" + "".join(f"{g},{L},{r},{s},{v}\n" for (g, L, r, s), v in ps.items()))
    if stage == "1":
        rows = [f"{g} {L} {s} 0 {ps[g, L, 0, s]} 0.5 {b}".strip() for g in GENS for L in SECTIONS for s in SEEDS for b in ("", "bare")]
    else:
        e = json.loads((RES / "eligible.json").read_text())
        rows = [f"{g} {L} {s} {r} {ps[g, L, r, s]} {e[g + L]:.4f}" for r in RATES if r for g in GENS for L in SECTIONS for s in SEEDS]
    print("\n".join(rows))

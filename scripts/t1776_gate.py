"""T1776 gate: planted and raw Latin. Reads no Voynich file."""
import random, sys
import t1776_lib as T

T.self_test()
words = T.words_of("Latin")
rows = []
for seed in T.SEEDS:
    planted = T.score(T.nine(T.plant(words, random.Random(seed + 10000))), T.runs_letters, seed)
    raw = T.score(T.nine(words), T.runs_letters, seed)
    rows.append(dict(seed=seed, planted=planted, raw=raw,
                     planted_ok=planted["G"] is not None and planted["G"] >= T.PLANT,
                     raw_ok=raw["G"] is not None and raw["G"] <= T.RAW))
n_planted, n_raw = sum(r["planted_ok"] for r in rows), sum(r["raw_ok"] for r in rows)
ok = n_planted == 5 and n_raw == 5
md = ["# T1776 gate: planted and raw Latin\n",
      "| Seed | Text | Types before | Types after | Link before | Link after | G | Bar | Result |",
      "|---:|---|---:|---:|---:|---:|---:|---|---|"]
for r in rows:
    for key, label, bar in (("planted", "planted", "at least 1.3"), ("raw", "raw", "at most 1.0")):
        s = r[key]
        md.append(f"| {r['seed']} | {label} | {s['types_before']} | {s['types_after']} | {s['before']:.4f} | {s['after']:.4f} "
                  f"| {s['G']:.4f} | {bar} | {'pass' if r[key + '_ok'] else 'fail'} |")
md.append(f"\nPlanted: {n_planted} of 5 pass. Raw: {n_raw} of 5 pass. Gate: **{'pass' if ok else 'FAIL (control-failed)'}**.")
T.write("gate", dict(rows=rows, ok=ok), md)
print("\n".join(md))
sys.exit(0 if ok else 2)

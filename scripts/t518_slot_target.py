"""T518: share of slot-regular words (Zattera's 12 slots, T463) in the model texts, against the Voynich.
Plan and rule: results/t518/plan.md. SLOTDL holds the v4j clone and ivtff (control 1 and 2).
Usage: t518_slot_target.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, random, statistics, subprocess, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t463_slots as S  # noqa: E402

repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve()
OUT, SLOTDL = Path(sys.argv[5]).resolve(), Path(sys.argv[6]).resolve()
RES = HERE.parent / "results"
T515 = "af0fc1f"
# T448 traits missed (of 12) as published by each model's own report
MISSED = {("T503", "A"): "3", ("T503", "B"): "1", ("T509", "B"): "3", ("T466 Latin", "A"): "4", ("T466 Latin", "B"): "5",
          ("T466 Italian", "A"): "5", ("T466 Italian", "B"): "6", ("Timm", "A"): "7", ("Timm", "B"): "4",
          ("Naibbe archive", "A"): "8", ("Naibbe archive", "B"): "7"}
md, js = [], {}


def P(s=""):
    md.append(s); print(s, flush=True)


def lines_of(text): return [[tuple(w) for w in json.loads(l)] for l in text.splitlines()]
def words_of(lines): return [w for ln in lines for w in ln]


def score(words):
    """Shares of glyph-tuple words; unreadable ones are left out of the shares."""
    slot = [S.eva_to_slot("".join(w)) for w in words]
    st = S.stats(Counter(s for s in slot if s))
    out = {f"{m}_{k}": st["share"][m][k] for m in ("tok", "typ") for k in "RSU"}
    out.update(N=len(words), readable=100 * st["N"] / len(words), top_u=st["unstructured_top"][:6])
    return out


def voynich_at(words, n):
    if n >= len(words): return score(words)
    rnd = random.Random(518)
    reps = [score(rnd.sample(words, n)) for _ in range(20)]
    return {k: statistics.mean(r[k] for r in reps) for k in reps[0] if k != "top_u"} | {"N": n}


def save(lines, name):
    (OUT / f"{name}.lines.jsonl").write_text("".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in lines))


def controls():
    P("## Controls\n")
    conc, _ = S.read_conc(SLOTDL / S.CONC_DIR / "Interlinear_slot_ivtff_1.5.txt", "slot")
    s = S.stats(conc)
    c1 = s["N"] == S.PUB_N["N"] and s["T"] == S.PUB_N["T"] and all(s[m][k] == S.PUB_N[m][k] for m in ("tok", "typ") for k in "RSU")
    P(f"1. Zattera's concordance, eight cells equal to the published counts: {c1} ({'pass' if c1 else 'FAIL'})")
    per, _, _ = S.read_ivtff(SLOTDL / "ivtff/ZL3b-n.txt")
    got = {L: S.stats(per[L])["share"] for L in "AB"}
    want = {"A": (80.1, 49.0), "B": (84.7, 49.1)}
    c2 = all(abs(got[L]["tok"]["R"] - want[L][0]) <= .05 and abs(got[L]["typ"]["R"] - want[L][1]) <= .05 for L in "AB")
    P("2. T463's ZL3b regular shares (tokens/types): " + ", ".join(f"{L} {got[L]['tok']['R']:.1f}/{got[L]['typ']['R']:.1f}" for L in "AB")
      + f" ({'pass' if c2 else 'FAIL'})")
    rnd = random.Random(518); sh = Counter()
    for w, n in conc.items():
        for _ in range(n):
            u = list(w); rnd.shuffle(u); sh["".join(u)] += 1
    floor = S.stats(sh)["share"]["tok"]["R"]
    c3 = s["share"]["tok"]["R"] - floor >= 30
    P(f"3. Shuffled floor: {floor:.1f}% against {s['share']['tok']['R']:.1f}% ({'pass' if c3 else 'FAIL'})\n")
    return c1 and c2 and c3


def texts():
    """(model, section, seed label, words) for every scored text."""
    for L in "AB":
        for suf, seed in [("", 455)] + [(f"_seed{i}", i) for i in range(456, 460)]:
            yield "T503", L, seed, words_of(lines_of((RES / f"t503/common_r020_{L}{suf}.lines.jsonl").read_text()))
    for i in range(480, 485):
        yield "T509", "B", i, words_of(lines_of((RES / f"t509/r2_q070_m025_fixed_s200_f006_B_seed{i}.lines.jsonl").read_text()))
    for lang in ("Latin", "Italian"):
        for L in "AB":
            yield f"T466 {lang}", L, "", words_of(lines_of((RES / f"t466/r2_q050_m025_{lang.lower()}_{L}.lines.jsonl").read_text()))
    for i in (520, 521):
        name = f"r2_q050_m025_fixed_s2000_f015_A_seed{i}"
        lines = lines_of(subprocess.check_output(["git", "-C", str(HERE), "show", f"{T515}:results/t515/{name}.lines.jsonl"], text=True))
        save(lines, f"t515_{name}")
        yield "T515", "A", i, words_of(lines)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    for L in "AB":
        V = SC.structure(L)
        T = SC.wrap_into(tm, SC.skeleton(V), SC.mean_len(tm[:20000]) / SC.mean_len(SC.words(V)))
        lines = [ln for pg in T for para in pg for ln in para]
        save(lines, f"timm_{L}")
        yield "Timm", L, "", words_of(lines)
    for lang in ("Latin", "Italian"):
        for L in "AB":
            yield f"Naibbe q0 {lang}", L, "", words_of(lines_of((RES / f"t461/q000_{lang.lower()}_{L}.lines.jsonl").read_text()))
    for L in "AB":
        yield "Naibbe archive", L, "", words_of(lines_of((RES / f"t461/archive_naibbe_{L}.lines.jsonl").read_text()))


def main():
    mx.setup(repo, dl); OUT.mkdir(parents=True, exist_ok=True)
    P("# T518 results: slot-regular share of the model texts\n")
    P("Plan and rule: `plan.md`. Classifier and converter: `scripts/t463_slots.py`.\n")
    if not controls():
        P("Verdict: control-failed. Nothing scored.")
        (OUT / "t518.md").write_text("\n".join(md) + "\n"); return
    voy = {L: [w for w in SC.words(SC.structure(L))] for L in "AB"}
    groups = {}
    for model, L, seed, ws in texts():
        ws = ws[:len(voy[L])]
        r = score(ws); r["seed"] = seed
        groups.setdefault((model, L), []).append(r)
    rows = []
    for (model, L), rs in groups.items():
        med = {k: statistics.median(r[k] for r in rs) for k in rs[0] if k not in ("top_u", "seed")}
        v = voynich_at(voy[L], int(med["N"]))
        ok = min(r["readable"] for r in rs) >= 95
        rows.append(dict(model=model, L=L, med=med, v=v, seeds=rs, ok=ok, gap=med["tok_R"] - v["tok_R"] if ok else None,
                         gap_typ=med["typ_R"] - v["typ_R"] if ok else None))
    rows.sort(key=lambda r: r["L"])
    P("## Shares\n")
    P("Medians over seeds, percent. Gap = model minus Voynich at the same token count, in points. "
      "T448 missed is quoted from each model's report; the slot share is not part of that count.\n")
    P("| Model | Section | Seeds | Tokens | Readable | Reg tok | Gap | Reg typ | Gap | Sep tok | Uns tok | Sep typ | Uns typ | T448 missed |")
    P("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    cells = lambda m: f"{m['tok_S']:.1f} | {m['tok_U']:.1f} | {m['typ_S']:.1f} | {m['typ_U']:.1f}"
    for L in "AB":
        v = voynich_at(voy[L], len(voy[L]))
        P(f"| **Voynich** | {L} | - | {v['N']:,} | {v['readable']:.1f} | {v['tok_R']:.1f} | - | {v['typ_R']:.1f} | - | {cells(v)} | - |")
        for r in (r for r in rows if r["L"] == L):
            m = r["med"]
            gap, gt = (f"{r['gap']:+.1f}", f"{r['gap_typ']:+.1f}") if r["ok"] else ("abstain", "abstain")
            P(f"| {r['model']} | {L} | {len(r['seeds'])} | {int(m['N']):,} | {m['readable']:.1f} | {m['tok_R']:.1f} | {gap} | "
              f"{m['typ_R']:.1f} | {gt} | {cells(m)} | {MISSED.get((r['model'], L), '-')} |")
    short = [r for r in rows if r["med"]["N"] < len(voy[r["L"]])]
    if short:
        P("\nShorter texts, Voynich subsampled to their count (20 reps): " + "; ".join(
            f"{r['model']} {r['L']} {int(r['med']['N']):,} tokens, Voynich {r['v']['tok_R']:.1f} / {r['v']['typ_R']:.1f}" for r in short) + ".")
    P("\n## Range over seeds\n")
    P("| Model | Section | Reg tok, min to max | Reg typ, min to max |\n|---|---|---:|---:|")
    for r in rows:
        if len(r["seeds"]) > 1:
            a, b = [s["tok_R"] for s in r["seeds"]], [s["typ_R"] for s in r["seeds"]]
            P(f"| {r['model']} | {r['L']} | {min(a):.1f} to {max(a):.1f} | {min(b):.1f} to {max(b):.1f} |")
    P("\n## Open leads: regular token share more than 5 points from the Voynich\n")
    leads = [r for r in rows if r["ok"] and abs(r["gap"]) > 5]
    for i, r in enumerate(leads, 1): P(f"{i}. {r['model']}, {r['L']}: {r['gap']:+.1f} points")
    if not leads: P("None.")
    P("\n## Reading\n")
    P("- Three of 16 model and section rows are within 5 points on regular tokens: T515 on A, T509 and T466 Italian on B.")
    P("- On types only T509 on B is within 5 points (+3.1). The cipher and Naibbe rows without run-together words are 22 to 32 points high.")
    P("- T509 and T515 are the two cipher settings that run words together. That this is why they sit closer is an inference; "
      "no paired run without it was scored.")
    P("- Timm is the only model below the Voynich, on both sections.")
    P("- Near the line: T466 on B (+5.1 Latin, +4.7 Italian). T503's A seeds run from 83.2 to 87.8, so some fall inside the band.")
    P("- T515 comes from an unmerged branch (commit af0fc1f). Its two texts are copied here.")
    P("- Exploratory: nothing here tests whether adding the slot grammar to a generator would improve the scorecard.")
    P("\n## Commonest unseparable words, first seed (Slot alphabet, count)\n")
    for r in rows:
        P(f"- {r['model']} {r['L']}: " + (", ".join(f"{w} {n}" for w, n in r["seeds"][0]["top_u"]) or "none"))
    (OUT / "t518.md").write_text("\n".join(md) + "\n")
    (OUT / "t518.json").write_text(json.dumps(dict(rows=rows, voynich={L: voynich_at(voy[L], len(voy[L])) for L in "AB"}), indent=1))


if __name__ == "__main__":
    main()

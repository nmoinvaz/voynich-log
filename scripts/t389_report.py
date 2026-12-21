"""T389: tables and verdicts from the panel's JSON lines (rule posted on #32 before the run).
Usage: t389_report.py OUTDIR FILE.jsonl...   writes OUTDIR/stage1.md, OUTDIR/stage2.md, OUTDIR/verdicts.md"""
import collections, json, sys
from pathlib import Path

NAMES = {"1": "1 Three parts", "2": "2 Junction", "3": "3 First glyph first", "4": "4 Stops at pen jumps", "5": "5 Openings carry no message",
         "6": "6 Vertical echo", "7": "7 Word is one unit", "8": "8 Line-end form", "10": "10 End lock"}
ORDER = ["1", "2", "3", "4", "5", "6", "7", "8", "10"]
GROUPS = [("noplain", "No plaintext"), ("plain", "Plaintext, no cipher"), ("cipher", "Cipher")]


def cell(r):
    i, x = r["item"], r.get("res", {})
    if r["positive"] is None: return "n/a (" + r.get("note", "") + ")"
    s = "**+**" if r["positive"] else "−"
    try:
        if i == "1": d = " / ".join(f"{x[l]['gain']:+.2f} a{x[l]['best'][0]}b{x[l]['best'][1]}" for l in "AB")
        elif i == "2": d = " / ".join(f"{x[l]['mi_z']:.1f}, {x[l]['same_z']:.1f}" for l in "AB")
        elif i == "3": d = " / ".join(f"{x[l]['f_given_rest']:.1f}, {x[l]['rest_given_f']:.1f}" for l in "AB")
        elif i == "4":
            b, g = x["brk"], x["gap"]; d = f"break {b['z']:.1f} (in-line {b['s50']:.1f})" + (f"; gap {g['z']:.1f} {g['verdict']}" if g else "")
        elif i == "5": d = f"{x['combined']:.2f}"
        elif i == "6": d = f"{x['peak']:+.3f}, z {x['z0']:.1f}"
        elif i == "7": d = " / ".join(f"{x[l]['R_es']:.2f} {x[l]['R_ee']:.2f} {x[l]['R_ss']:.2f}" for l in "AB")
        elif i == "8": d = (",".join(x["forms"]) or "none") + f"; top {x['top'][0][0]} {x['top'][0][1]:+.3f} (z {x['top'][0][2]:.1f})"
        elif i == "10": d = f"{r['score']:.3f}"
        else: d = ""
    except (KeyError, TypeError, IndexError) as e: d = f"? {e}"
    return f"{s} {d}"


def table(R, stage, items):
    texts = list(dict.fromkeys(r["text"] for r in R if r["stage"] == stage))
    if stage == 2: texts = ["Voynich", "Voynich shuffled"] + texts
    by = {(r["text"], r["item"]): r for r in R if r["stage"] == stage or (stage == 2 and r["text"].startswith("Voynich") and r["stage"] == 1)}
    out = ["| Text | Group | " + " | ".join(NAMES[i] for i in items) + " |", "|---|---|" + "---|" * len(items)]
    for t in texts:
        g = next((r["group"] for r in R if r["text"] == t), "")
        out.append(f"| {t} | {g} | " + " | ".join(cell(by[(t, i)]) if (t, i) in by else "not run" for i in items) + " |")
    return "\n".join(out)


def verdicts(R):
    out = ["| Item | Verdict | Voynich rank (stage 1) | Voynich rank (stage 2) | Panel positive | " + " | ".join(n for _, n in GROUPS) + " | Shuffled | Cannot take |",
           "|---|---|---:|---:|---:|---:|---:|---:|---|---|"]
    rows = {}
    for i in ORDER:
        rs = [r for r in R if r["item"] == i]
        if not rs: continue
        v = next((r for r in rs if r["text"] == "Voynich"), None); sh = next((r for r in rs if r["text"] == "Voynich shuffled"), None)
        panel = [r for r in rs if r["group"] not in ("voynich", "shuffle")]; ok = [r for r in panel if r["positive"] is not None]
        na = [r["text"] for r in panel if r["positive"] is None]
        pos = sum(r["positive"] for r in ok); nat = [r for r in ok if r["group"] == "plain"]; npos = sum(r["positive"] for r in nat)
        share = pos / len(ok) if ok else float("nan")
        shuf_neg = sh is not None and sh["positive"] is False
        specific = v and v["positive"] and share <= .2 and (shuf_neg or i == "10")
        generic = nat and npos / len(nat) >= .5
        verdict = ("Voynich negative" if not (v and v["positive"]) else "Voynich-specific" if specific else "generic" if generic else "partly specific")
        ranks = []
        for st in (1, 2):
            sc = [(r["score"], r["text"]) for r in rs if (r["stage"] == st or (st == 2 and r["text"].startswith("Voynich"))) and r["score"] is not None]
            if st == 2 and not any(r["stage"] == 2 for r in rs): ranks.append("-"); continue
            vs = v["score"] if v else None
            if vs is None or not sc: ranks.append("-"); continue
            above = sum(s > vs for s, _ in sc); tie = sum(s == vs for s, t in sc if t != "Voynich")
            ranks.append(f"{above + 1} of {len(sc)}" + (f" (tied {tie})" if tie else ""))
        grp = []
        for g, _ in GROUPS:
            gg = [r for r in ok if r["group"] == g]; grp.append(f"{sum(r['positive'] for r in gg)}/{len(gg)}")
        pos_names = [r["text"] + (" (s2)" if r["stage"] == 2 else "") for r in ok if r["positive"]]
        rows[i] = dict(verdict=verdict, share=share, pos=pos, n=len(ok), npos=npos, nnat=len(nat), positives=pos_names, shuf=sh["positive"] if sh else None)
        out.append(f"| {NAMES[i]} | **{verdict}** | {ranks[0]} | {ranks[1]} | {pos}/{len(ok)} ({share:.0%}) | " + " | ".join(grp)
                   + f" | {'+' if sh and sh['positive'] else '−' if sh else '-'}{' (not counted)' if i == '10' else ''} | {', '.join(na) or '-'} |")
    return "\n".join(out), rows


if __name__ == "__main__":
    od = Path(sys.argv[1]); R = [json.loads(l) for f in sys.argv[2:] for l in Path(f).read_text().splitlines() if l.strip()]
    seen = {}
    for r in R: seen[(r["stage"], r["text"], r["item"])] = r
    R = list(seen.values())
    s1 = [r for r in R if r["stage"] == 1]; s2 = [r for r in R if r["stage"] == 2]
    leg = ("**+** = positive by the item's own Voynich-side threshold (rule posted on #32 before the run); − = negative. Numbers: "
           "1 both-off minus first-off ratio and T225 best cell, A / B; 2 junction MI z, same-glyph z, A / B; 3 z(end -> F given rest), z(end -> rest given F), A / B; "
           "4 T380 line-break z (matched in-line median) and T328 stem-gap z and call; 5 combined z; 6 peak, z at d = 0; 7 ratios end-start, end-end, start-start, A / B; "
           "8 line-end forms found, top excess (z); 10 end lock.")
    (od / "stage1.md").write_text("## T389 stage 1: panel texts poured into the Voynich's lines\n\n" + leg + "\n\n" + table(R, 1, ORDER) + "\n")
    if s2: (od / "stage2.md").write_text("## T389 stage 2: panel texts in their own lines\n\nVoynich rows are stage 1's (same layout). " + leg + "\n\n"
                                         + table(R, 2, ["4", "5", "6", "8", "10"]) + "\n")
    v, rows = verdicts(R)
    (od / "verdicts.md").write_text("## T389 verdicts\n\n" + v + "\n\n" + "\n".join(f"- {NAMES[i]}: positive panel texts: {', '.join(d['positives']) or 'none'}" for i, d in rows.items()) + "\n")
    print((od / "verdicts.md").read_text())

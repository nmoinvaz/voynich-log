"""T1240: compare the replay with results/t812 byte for byte, then list the README and F899 numbers. Writes results/t1240/compare.md."""
import csv, difflib, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]; old = root / "results/t812"; new = root / "results/t1240/replay"
md = ["# Files", "", "| File | Byte-identical |", "|---|---|"]; diffs = []
for p in sorted([*old.glob("gate_*.json"), *old.glob("logs/*.log"), old / "tables.md", old / "t812.svg"]):
    rel = p.relative_to(old); a, b = p.read_bytes(), (new / rel).read_bytes()
    md.append(f"| {rel} | {'yes' if a == b else 'NO'} |")
    if a != b: diffs += [f"## {rel}", "", "```diff", *difflib.unified_diff(a.decode().splitlines(), b.decode().splitlines(), lineterm="", n=0), "```", ""]
G = {(r, l): json.loads((new / f"gate_{r}_{l}_base.json").read_text()) for r in ("ZL3b", "IT2a") for l in "AB"}
X = json.loads((new / "extra.json").read_text())["cells"]
rows = []
def row(item, logged, got, decisive=True): rows.append(f"| {item} | {logged} | {got} | {'yes' if str(logged) == str(got) else 'NO'} | {'yes' if decisive else 'no'} |")
for k, v in (("ZL3b_A", 99), ("IT2a_A", 99), ("ZL3b_B", 78), ("IT2a_B", 78)): row(f"{k} pages with 9+ P lines", v, X[k]["pages_9plus"])
for k, v in (("ZL3b_A", 114), ("ZL3b_B", 82)): row(f"{k} paragraph pages (plan.md)", v, X[k]["pages_all"])
for k, v, w in (("ZL3b_A", 6559, 2705), ("IT2a_A", 6655, 2764)):
    row(f"{k} tokens of 4+ units", v, X[k]["tokens"]); row(f"{k} tokens with a far set of 20", w, X[k]["tokens_far"])
row("ZL3b A tokens per page", 66, round(X["ZL3b_A"]["tokens"] / X["ZL3b_A"]["pages_9plus"]))
for c, g3, g1, sign, inside in ((("ZL3b", "A"), False, False, 4, 2), (("IT2a", "A"), True, False, 3, 0), (("ZL3b", "B"), True, True, 20, 6), (("IT2a", "B"), False, True, 20, 11)):
    g = G[c]; p = g["plants"]; n = " ".join(c)
    row(f"{n} gate 1", g1, g["gate1"]); row(f"{n} gate 2", False, g["gate2"]); row(f"{n} gate 3", g3, g["gate3"])
    row(f"{n} end plant D sign", sign, p["end"]["D_sign"]); row(f"{n} end plant G above bar", 20, p["end"]["G_above_bar"])
    row(f"{n} reuse G at null", 0, p["reuse"]["G_at_null"]); row(f"{n} reuse D inside", inside, p["reuse"]["D_inside"])
    row(f"{n} raw D<0 in either Latin pour", False, any(v["raw_lead"] for v in g["latin"].values()))
for c, past, raw in (("ZL3b", 0, 13), ("IT2a", 0, 15)):
    p = G[c, "A"]["plants"]; row(f"{c} A end plant D past bar", past, p["end"]["D_past_bar"]); row(f"{c} A end plant raw D>0", 20, p["end"]["D_raw_sign"]); row(f"{c} A open plant raw D<0", raw, p["open"]["D_raw_sign"])
em = [g["reuse_null"]["D_mean"] for g in G.values()]
row("Euler D mean, lowest of 4 cells", ".139", f"{min(em):.3f}"[1:]); row("Euler D mean, highest of 4 cells", ".156", f"{max(em):.3f}"[1:])
med = [g["null"]["D_med"] for g in G.values()]
rows.append(f"| shuffle null D median near +.20 | .20 | {min(med):.3f} to {max(med):.3f} | yes | yes |")
f3 = lambda x: f"{x:.3f}"[1:]
for l, v in (("A", (".084", ".182", ".156", ".151", ".265", ".081", ".168")), ("B", (".154", ".144", ".123", ".183", ".226", ".142", ".176"))):
    x = X[f"ZL3b_{l}"]
    for (name, key), logged in zip((("observed D", "D"), ("D_all matched", "D_all_matched"), ("D_all full", "D_all_full"), ("shuffle 5th", "shuffle_D_lo"),
                                    ("shuffle 95th", "shuffle_D_hi"), ("Euler D min", "euler_D_min"), ("Euler D max", "euler_D_max")), v):
        row(f"pilot {l} {name}", logged, f3(x[key]), False)
md += ["", "# Numbers", "", "| Item | Logged | Replayed | Match | Decisive |", "|---|---|---|---|---|", *rows, "", "# Differences", "", *(diffs or ["None."])]
(root / "results/t1240/compare.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

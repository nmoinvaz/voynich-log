"""T536 report: the reader control from t536.json, diag.json and T533's runs. Usage: t536_report.py RESULTS"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
RES = Path(sys.argv[1])
new, old, diag = (json.loads((RES / p).read_text()) for p in ("t536/t536.json", "t533/t533.json", "t536/diag.json"))
rows = [("Latin Bible (T533, seeds 600-604)", L, [old["verdict_runs"][f"{L}|0.4|{s}"]["recovered"] for s in range(600, 605)]) for L in "BA"]
for n, name, reader in (("italian", "Italian Bible", "Italian Bible"), ("pliny", "Pliny", "Latin Bible"), ("pliny20", "Pliny 20 (exploratory)", "Latin Bible")):
    rows += [(f"{name}, {reader} letter model", L, [new["runs"][f"{n}|{L}|{s}"]["recovered"] for s in range(620, 625)]) for L in "BA"]
    if n in ("pliny", "pliny20"):
        rows += [(f"{name}, held-out Pliny letter model (post hoc)", L, [diag[f"{n}|{L}|{s}"]["pliny model"] for s in range(620, 625)]) for L in "BA"]
md = ["## T536: T533's scribe on other plaintexts", "", "Plan: plan.md. Controls and each plaintext's first 200 letters: controls.md.", "",
      "Verdict: **control-failed**. The reader is under 99% on Pliny, so no trait, gate or slot share was measured.", "",
      "### Plaintext letters recovered (bar 99%)", "", "| Text and reader | Section | Seed 1 | 2 | 3 | 4 | 5 | Under 99% |",
      "|---|---|" + "---:|" * 6,
      *(f"| {name} | {L} | " + " | ".join(f"{v:.2%}" for v in vs) + f" | {sum(v < .99 for v in vs)} |" for name, L, vs in rows), "",
      "Seeds are 620-624 except the Latin Bible's.", "", "## Other controls", "",
      "- T533's Latin Bible seed 600, B and A: lines and layout byte-identical.", "- T518's three controls pass.",
      "- No spelling is shared between letters and no entry's edge glyph changed, on any text.",
      "- Herbal/medical text: untestable. Dioscorides is Greek and the Regimen has 14,460 letters.", "",
      "## Reading", "",
      "- The cipher and tables work on all three texts. The misses are the reader's letter model not fitting Pliny.",
      "- A model from the 40,000 Pliny words past the plaintext lifts all 20 Pliny texts to 99% or more. Chosen after the failure.",
      "- Whether T533's fit holds on another plaintext is still open. A rerun needs a new registration and fresh seeds.", "",
      "Saved texts: seed 620 of each plaintext and section. Graph: `t536.svg` (`scripts/t536_graph.py`)."]
(RES / "t536/t536.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

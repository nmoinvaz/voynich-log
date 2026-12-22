"""Write each T389 text's line openings by paragraph, coded for T658. See results/t677/plan.md.
Usage: t677_prep.py REPO BIBLES WORK DL OUT.json"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t389_panel as panel
import t658_screen as screen

CODES = "qCHodystkpf"
TEXTS = [(stage, name) for stage, names in ((1, panel.STAGE1), (2, panel.STAGE2)) for name in names[2:]]


def encode(paras):
    paras = [[screen.BENCH.get(g, g) for g in p] for p in paras]
    seen = Counter(g for p in paras for g in p)
    top = sorted(seen, key=lambda g: (-seen[g], str(g)))[:len(CODES)]
    code = dict(zip(top, CODES))
    return ([str(g) for g in top], ["".join(code.get(g, "X") for g in p) for p in paras],
            sum(seen[g] for g in top) / sum(seen.values()))


def main(repo, bibles, dl, out):
    panel.setup(repo, bibles, dl)
    texts = []
    for stage, name in TEXTS:
        blocks = panel.L_to_P(panel.text(name, stage)["L"])
        top, paras, share = encode([[line[0][0] for line in b["lines"]] for b in blocks])
        texts.append(dict(name=name, stage=stage, classes=top, covered=share, paras=paras))
        print(f"{stage} {name}: {len(paras)} paragraphs, {sum(map(len, paras))} lines, named classes {share:.3f}", flush=True)
    out.write_text(json.dumps(texts, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(len(texts), "texts", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5]))

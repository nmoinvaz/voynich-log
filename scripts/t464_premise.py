"""T464 premise check: hapax shares of ZL3b labels, ring loci and running text, and of Timm's saved text, at full size
and at label-matched size. No generator is run here.
Usage: t464_premise.py REPO BIBLES WORK DL OUT_DIR"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t464_lib as L  # noqa: E402

if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    vx.setup(repo, dl); rnd = random.Random(464)
    loci = L.load(dl / "ivtff/ZL3b-n.txt")
    rows = []
    def row(name, items, words=None):
        h = L.hapax(items); rows.append((name, h)); return h
    G = {k: [x for x in loci if f(x["typ"])] for k, f in L.GROUPS.items()}
    dropped = {k: sum(1 for x in v if not x["ok"]) for k, v in G.items()}
    for k, v in G.items():
        ok = [x for x in v if x["ok"]]
        row(f"{k} loci, whole string", [L.lab_str(x["words"]) for x in ok])
        row(f"{k} loci, words", ["".join(w) for x in ok for w in x["words"]])
        if k != "run":
            bysec = collections.defaultdict(list)
            for x in ok: bysec[x["sec"]].append(L.lab_str(x["words"]))
            for s, it in sorted(bysec.items(), key=lambda kv: str(kv[0])):
                if len(it) >= 20: row(f"  {k} section {s}", it)
    lr = [x for x in G["label"] + G["ring"] if x["ok"]]
    row("label+ring loci, whole string", [L.lab_str(x["words"]) for x in lr])
    run_ok = [x for x in G["run"] if x["ok"]]
    runw = [("".join(w), x["page"], x["sec"]) for x in run_ok for w in x["words"]]
    row("running text words, whole", [w for w, _, _ in runw])
    bysec = collections.defaultdict(list)
    for w, p, s in runw: bysec[s].append(w)
    for s, it in sorted(bysec.items(), key=lambda kv: str(kv[0])): row(f"  run section {s}", it)
    # matched size: random words, and a random block of consecutive words, N = label count
    n_lab = sum(1 for x in G["label"] if x["ok"])
    ws = [w for w, _, _ in runw]
    for tag, f in (("random words", lambda: rnd.sample(ws, n_lab)),
                   ("consecutive block", lambda: (lambda i: ws[i:i + n_lab])(rnd.randrange(len(ws) - n_lab)))):
        r = [L.hapax(f()) for _ in range(500)]
        rows.append((f"running text {tag}, N={n_lab} (mean of 500)", {"N": n_lab, "V": statistics.mean(h["V"] for h in r), "h": statistics.mean(h["h"] for h in r), "type": statistics.mean(h["type"] for h in r), "tok": statistics.mean(h["tok"] for h in r)}))
    # per-section matched to that section's label count
    lab_by_sec = collections.Counter(x["sec"] for x in G["label"] if x["ok"])
    for s, n in sorted(lab_by_sec.items(), key=lambda kv: str(kv[0])):
        pool = bysec.get(s, [])
        if n >= 20 and len(pool) > n:
            r = [L.hapax(rnd.sample(pool, n)) for _ in range(300)]
            rows.append((f"  running text section {s}, N={n} random words", {"N": n, "V": statistics.mean(h["V"] for h in r), "h": statistics.mean(h["h"] for h in r), "type": statistics.mean(h["type"] for h in r), "tok": statistics.mean(h["tok"] for h in r)}))
    tw = vx.timm()
    row("Timm saved text, whole", tw)
    r = [L.hapax(rnd.sample(tw, n_lab)) for _ in range(500)]
    rows.append((f"Timm saved, random words N={n_lab}", {"N": n_lab, "V": statistics.mean(h["V"] for h in r), "h": statistics.mean(h["h"] for h in r), "type": statistics.mean(h["type"] for h in r), "tok": statistics.mean(h["tok"] for h in r)}))
    # per 300-word page
    pgs = vx.pages(ws, 300); sh = [L.hapax(p)["type"] for p in pgs]
    rows.append(("running text, 300-word pages (mean)", {"N": 300, "V": 0, "h": 0, "type": statistics.mean(sh), "tok": statistics.mean(L.hapax(p)["tok"] for p in pgs)}))
    pgs = vx.pages(tw, 300); sh = [L.hapax(p)["type"] for p in pgs]
    rows.append(("Timm saved, 300-word pages (mean)", {"N": 300, "V": 0, "h": 0, "type": statistics.mean(sh), "tok": statistics.mean(L.hapax(p)["tok"] for p in pgs)}))
    lines = ["# T464 premise check: hapax shares in ZL3b", "",
             f"Loci dropped for unreadable characters: {dropped}. Type share = hapax types / types; token share = hapax types / tokens.", "",
             "| Set | N | V | hapax | type share | token share |", "|---|---:|---:|---:|---:|---:|"]
    for n, h in rows: lines.append(f"| {n} | {h['N']} | {h['V']:.0f} | {h['h']:.0f} | {h['type']:.3f} | {h['tok']:.3f} |")
    (out / "premise.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))

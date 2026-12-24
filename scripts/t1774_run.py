"""T1774: regenerate every model at its deciding seed under PYTHONHASHSEED 0 to 4, 2 processes at a time.
Usage: t1774_run.py WORKDIR"""
import concurrent.futures, hashlib, json, os, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results/t1774"
SEEDS = {"T213": 7, "T333": 7, "T335": 7, "T466": 461, "T467": 455, "T486": 455, "T530": 590, "T544": 660, "T546": 680}
HASH = range(5)


def clean(s, work):
    for old, new in ((str(work), "<scratch>"), (str(HERE.parent), "."), (str(Path.home()), "~")):
        s = s.replace(old, new)
    return s


def one(work, model, L, seed, k):
    stem = work / f"{model}_{L}_{seed}_h{k}"
    text, check = Path(f"{stem}.jsonl"), Path(f"{stem}.check.json")
    p = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1774_gen.py"), model, L, str(seed), str(text), str(check), str(work / f"w{k}")],
                       env={**os.environ, "PYTHONHASHSEED": str(k)}, capture_output=True, text=True)
    res = dict(model=model, section=L, seed=seed, hashseed=k, exit=p.returncode)
    if p.returncode:
        res["error"] = clean(p.stderr[-1500:], work)
    else:
        res.update(json.loads(check.read_text()), sha256=hashlib.sha256(text.read_bytes()).hexdigest())
    print(model, L, seed, k, "exit", p.returncode, res.get("words"), res.get("same_as_saved"), flush=True)
    return res


def main():
    work = Path(sys.argv[1]).resolve(); work.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        runs = list(pool.map(lambda j: one(work, *j), [(m, L, s, k) for m, s in SEEDS.items() for L in "AB" for k in HASH]))
        more = []
        for r in runs:
            if r["hashseed"] or r["exit"] or r["words"] >= r["section_words"]: continue
            have, seed = r["words"], r["seed"]
            while have < r["section_words"]:
                seed += 1; x = one(work, r["model"], r["section"], seed, 0); more.append(x)
                if x["exit"]: break
                have += x["words"]
    (OUT / "texts").mkdir(parents=True, exist_ok=True)
    for r in runs:
        if r["hashseed"] == 0 and not r["exit"] and not r["same_as_saved"]:
            text = work / f"{r['model']}_{r['section']}_{r['seed']}_h0.jsonl"
            (OUT / "texts" / f"{r['model']}_{r['section']}.jsonl").write_bytes(text.read_bytes())
    (OUT / "gen.json").write_text(json.dumps(dict(runs=runs, appended=more), indent=1) + "\n")


if __name__ == "__main__":
    main()

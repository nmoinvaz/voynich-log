"""T1606 controls. Usage: t1606_gate.py DL pos|neg ZL3b|GC2a OUT_DIR"""
import json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1606_lib as L  # noqa: E402

DRAWS = 20
BARS = {"pos": 18, "neg": 19}


def main(dl, control, name, out):
    pages = L.load(dl, name)
    langs = {g: [(p["k"], p["n"]) for p in pages if p["L"] == g] for g in "AB"}
    ones = {g: L.fit_one(d) for g, d in langs.items() if len(d) >= 2}
    gap = abs(ones["A"]["mu"] - ones["B"]["mu"]) / 2
    res = dict(file=name, control=control, planted_gap=round(gap, 6), languages={})
    for g, data in langs.items():
        cell = res["languages"][g] = dict(pages=len(data))
        if len(data) < L.MIN_PAGES: cell["eligible"] = False; continue
        mu, rho = ones[g]["mu"], ones[g]["rho"]
        cell.update(eligible=True, mu=round(mu, 6), rho=round(rho, 6), draws=[])
        for i in range(DRAWS):
            r = random.Random(f"1606-{control}-{name}-{g}-{i}")
            if control == "pos":
                means = [min(L.MU_HI, max(L.MU_LO, m)) for m in (mu - .4 * gap, mu + .6 * gap)]
                truth = [0] * round(.6 * len(data)); truth += [1] * (len(data) - len(truth)); r.shuffle(truth)
                fake = [(L.draw(r, n, means[s], rho), n) for s, (_, n) in zip(truth, data)]
            else:
                fake = [(L.draw(r, n, mu, rho), n) for _, n in data]
            one, two = L.fit_one(fake), L.fit_two(fake)
            d = one["bic"] - two["bic"]
            row = dict(dbic=round(d, 4), capped_starts=two["capped_starts"])
            if control == "pos":
                acc = sum(a == b for a, b in zip(truth, two["state"])) / len(data)
                row.update(accuracy=round(acc, 4), passed=d > 10 and acc >= .85)
                cell["means"] = [round(m, 6) for m in means]
            else:
                row.update(passed=d < 10)
            cell["draws"].append(row)
            print(name, control, g, i, row, file=sys.stderr, flush=True)
        cell["passes"] = sum(x["passed"] for x in cell["draws"])
        cell["bar"] = BARS[control]
        cell["met"] = cell["passes"] >= BARS[control]
        print(f"{name} {control} {g}: {len(data)} pages, mu {mu:.3f}, rho {rho:.4f}, "
              f"{cell['passes']}/{DRAWS} pass (bar {BARS[control]}) {'met' if cell['met'] else 'MISSED'}")
    Path(out, f"{control}_{name}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
